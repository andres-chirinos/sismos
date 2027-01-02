#!/usr/bin/env python3
"""Extractor modular de fuentes sísmicas abiertas (EE.UU., Europa, Global y Sudamérica)
para el catálogo multi-bundle ODKN v0.4 en el cuadrante cercano a Bolivia [-75, -28, -52, -5].

Fuentes soportadas (100% abiertas, sin scraping no autorizado):
  - usgs   : USGS ComCat FDSNWS (EE.UU., CC0-1.0 / Dominio Público)
  - emsc   : EMSC / CSEM SeismicPortal FDSNWS (Europa, CC-BY-4.0; incluye aportes CSN/IGP/INPRES)
  - gfz    : GFZ GEOFON FDSNWS + red IPOC CX (Europa/Alemania, CC-BY-4.0)
  - usp_br : Centro de Sismologia da USP / RSBR FDSNWS (Brasil, FDSN abierto)
  - isc    : International Seismological Centre FDSNWS (Global, relocalizado >130 agencias)
  - gcmt   : Global CMT Project .ndk (EE.UU./Global, tensores de momento Mw y mecanismos focales)
  - csn_cl : CSN Universidad de Chile — Catálogo Relocalizado Zenodo 1982–2020 (CC-BY-4.0)
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import gzip
import io
import json
import logging
import math
import os
import random
import socket
import sys
import tempfile
import threading
import time
import zipfile
import zlib
from pathlib import Path
from typing import Any

import pandas as pd
import requests

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from pipelines.odkn_bundle_builder import SourceBundleSpec, write_source_bundle

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

MIN_LAT = -28.0
MAX_LAT = -5.0
MIN_LON = -75.0
MAX_LON = -52.0
USER_AGENT = "sismos-bolivia-odkn/0.4 (+https://github.com/andres-chirinos/sismos)"

STATUS_SCHEMA_VERSION = "1.0"
DEFAULT_WORKERS = 6
DEFAULT_CONNECT_TIMEOUT = 15.0
DEFAULT_READ_TIMEOUT = 60.0
DEFAULT_RETRIES = 3
DEFAULT_BACKOFF_BASE = 2.0
INCREMENTAL_LOOKBACK_DAYS = 45
WATERMARK_OVERLAP_DAYS = 14
MAX_INCREMENTAL_CHUNK_DAYS = 365
GCMT_QUICK_MAX_GAP_DAYS = 90
RETRYABLE_HTTP_STATUSES = frozenset({429, 500, 502, 503, 504})
LIVE_SOURCES = ("usgs", "emsc", "gfz", "usp_br", "isc", "gcmt")
GCMT_HISTORICAL_URL = "https://www.ldeo.columbia.edu/~gcmt/projects/CMT/catalog/jan76_dec25.ndk.gz"
GCMT_QUICK_URL = "https://www.ldeo.columbia.edu/~gcmt/projects/CMT/catalog/NEW_QUICK/qcmt.ndk"

FDSN_COLUMNS = [
    "agencia_codigo",
    "evento_id_agencia",
    "fecha_hora_utc",
    "latitud",
    "longitud",
    "profundidad_km",
    "magnitud",
    "tipo_magnitud",
    "autor_solucion",
    "catalogo_origen",
    "contribuyente_original",
    "id_contribuyente",
    "region_texto",
    "tipo_evento",
    "url_evento",
    "licencia_origen",
    "atribucion_texto",
    "capturado_en",
]

GCMT_EXTRA_COLUMNS = [
    "momento_escalar_dyn_cm",
    "strike_1",
    "dip_1",
    "rake_1",
    "strike_2",
    "dip_2",
    "rake_2",
]

SOURCE_SPECS: dict[str, SourceBundleSpec] = {
    "usgs": SourceBundleSpec(
        slug="usgs",
        title="Sismología Cuadrante Bolivia — USGS ComCat (EE.UU.)",
        title_en="Bolivia Quadrant Seismology — USGS ComCat (USA)",
        description="Catálogo sísmico abierto del U.S. Geological Survey (USGS ComCat FDSNWS) en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0] desde 2009.",
        agency_name="U.S. Geological Survey (USGS) — Earthquake Hazards Program",
        agency_url="https://earthquake.usgs.gov/fdsnws/event/1/",
        api_endpoint="https://earthquake.usgs.gov/fdsnws/event/1/query",
        license_spdx="CC0-1.0",
        license_url="https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits",
        attribution_text="U.S. Geological Survey (USGS) Earthquake Hazards Program — ComCat Catalog (Public Domain)",
        region_scope="EE.UU. / Global",
        accrual_periodicity="PT12H",
        min_magnitude_note="Sin filtro mínimo adicional (todos los eventos USGS ComCat en el cuadrante desde 2009).",
    ),
    "emsc": SourceBundleSpec(
        slug="emsc",
        title="Sismología Cuadrante Bolivia — EMSC / CSEM SeismicPortal (Europa)",
        title_en="Bolivia Quadrant Seismology — EMSC / CSEM SeismicPortal (Europe)",
        description="Catálogo sísmico abierto del European-Mediterranean Seismological Centre (EMSC/CSEM FDSNWS, CC-BY-4.0) en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0] para M >= 3.0.",
        agency_name="European-Mediterranean Seismological Centre (EMSC / CSEM)",
        agency_url="https://www.seismicportal.eu/fdsn-wsevent.html",
        api_endpoint="https://www.seismicportal.eu/fdsnws/event/1/query",
        license_spdx="CC-BY-4.0",
        license_url="https://creativecommons.org/licenses/by/4.0/",
        attribution_text="EMSC / CSEM SeismicPortal FDSN Event Web Service (CC BY 4.0)",
        region_scope="Europa / Global (integra contribuciones regionales CSN, IGP, INPRES)",
        accrual_periodicity="PT12H",
        min_magnitude_note="Umbral operativo `minmag >= 3.0` para capturar sismicidad regional relevante manteniendo el paquete compacto (< 50 MiB).",
        extra_notes=[
            "Incluye soluciones contribuyentes en tiempo real de agencias sudamericanas (p. ej. `CSN` Chile, `IGP` Perú, `INPRES` Argentina) preservadas en `autor_solucion` y `contribuyente_original`.",
        ],
    ),
    "gfz": SourceBundleSpec(
        slug="gfz",
        title="Sismología Cuadrante Bolivia — GFZ GEOFON + Red IPOC (Europa)",
        title_en="Bolivia Quadrant Seismology — GFZ GEOFON + IPOC Network (Europe)",
        description="Catálogo sísmico abierto del GFZ German Research Centre for Geosciences (GEOFON FDSNWS, CC-BY-4.0) con cobertura andina reforzada por la red IPOC (CX) en [-75.0, -28.0, -52.0, -5.0].",
        agency_name="GFZ German Research Centre for Geosciences — GEOFON Program",
        agency_url="https://geofon.gfz.de/fdsnws/event/1/",
        api_endpoint="https://geofon.gfz.de/fdsnws/event/1/query",
        license_spdx="CC-BY-4.0",
        license_url="https://creativecommons.org/licenses/by/4.0/",
        attribution_text="GFZ German Research Centre for Geosciences — GEOFON Seismic Catalog (CC BY 4.0)",
        region_scope="Europa (Alemania) / Andes Centrales (Red IPOC CX)",
        accrual_periodicity="PT12H",
        min_magnitude_note="Sin filtro mínimo adicional (todos los eventos GFZ GEOFON en el cuadrante desde 2009).",
    ),
    "usp_br": SourceBundleSpec(
        slug="usp_br",
        title="Sismología Cuadrante Bolivia — Centro de Sismologia da USP / RSBR (Brasil)",
        title_en="Bolivia Quadrant Seismology — USP Seismological Center / RSBR (Brazil)",
        description="Catálogo sísmico regional abierto del Centro de Sismologia da Universidade de São Paulo (IAG-USP / RSBR FDSNWS) en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0].",
        agency_name="Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR",
        agency_url="https://moho.iag.usp.br/rq/event",
        api_endpoint="https://moho.iag.usp.br/fdsnws/event/1/query",
        license_spdx="CC-BY-4.0",
        license_url="https://www.fdsn.org/datacenters/detail/USP/",
        attribution_text="Centro de Sismologia da USP / Rede Sismográfica Brasileira (RSBR) — FDSN Event Web Service",
        region_scope="Brasil / Sudamérica (flanco oriental, Pantanal y Chaco)",
        accrual_periodicity="P1D",
        min_magnitude_note="Sin filtro mínimo adicional (todos los eventos USP/RSBR en el cuadrante desde 2009).",
    ),
    "isc": SourceBundleSpec(
        slug="isc",
        title="Sismología Cuadrante Bolivia — ISC Bulletin Relocalizado (Global)",
        title_en="Bolivia Quadrant Seismology — ISC Relocated Bulletin (Global)",
        description="Boletín sísmico global relocalizado del International Seismological Centre (ISC FDSNWS) integrando >130 agencias mundiales y regionales en [-75.0, -28.0, -52.0, -5.0] para M >= 3.5.",
        agency_name="International Seismological Centre (ISC)",
        agency_url="https://www.isc.ac.uk/iscbulletin/",
        api_endpoint="https://www.isc.ac.uk/fdsnws/event/1/query",
        license_spdx="CC-BY-4.0",
        license_url="https://www.fdsn.org/datacenters/detail/ISC/",
        attribution_text="International Seismological Centre (ISC) On-line Bulletin, https://doi.org/10.31905/D808B830",
        region_scope="Global (Reino Unido; integra fases de CSN/GUC, IGP/LIM, INPRES/SJA, USP y OSC)",
        accrual_periodicity="P7D",
        min_magnitude_note="Umbral operativo `minmagnitude >= 3.5` para mantener el boletín relocalizado compacto y centrado en eventos triangulables.",
        extra_notes=[
            "El ISC Bulletin revisado tiene un desfase científico habitual de ~24 meses; los meses recientes reflejan el boletín provisional ISC.",
        ],
    ),
    "gcmt": SourceBundleSpec(
        slug="gcmt",
        title="Tensores de Momento Cuadrante Bolivia — Global CMT (EE.UU.)",
        title_en="Bolivia Quadrant Moment Tensors — Global CMT Project (USA)",
        description="Catálogo de tensores de momento centroide (Mw y planos nodales strike/dip/rake) del Global CMT Project (Lamont-Doherty / Harvard) en [-75.0, -28.0, -52.0, -5.0] desde 2009.",
        agency_name="Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory",
        agency_url="https://www.globalcmt.org/CMTfiles.html",
        api_endpoint="https://www.ldeo.columbia.edu/~gcmt/projects/CMT/catalog/jan76_dec25.ndk.gz",
        license_spdx="CC-BY-4.0",
        license_url="https://www.globalcmt.org/CMTcite.html",
        attribution_text="Global CMT Project (Dziewonski et al., 1981; Ekström et al., 2012), https://www.globalcmt.org/",
        region_scope="EE.UU. / Global (mecanismos focales Mw >= ~4.7)",
        accrual_periodicity="P7D",
        resource_name="gcmt_moment_tensors",
        dataset_slug="tensores_momento_gcmt",
        include_gcmt_fields=True,
        min_magnitude_note="Incluye todas las soluciones de tensor de momento centroide publicadas por Global CMT (`jan76_dec25.ndk.gz` + `qcmt.ndk`) en el cuadrante desde 2009.",
    ),
    "csn_cl": SourceBundleSpec(
        slug="csn_cl",
        title="Sismología Cuadrante Bolivia — CSN Chile Relocalizado 2009–2020 (Zenodo)",
        title_en="Bolivia Quadrant Seismology — CSN Chile Relocated 2009–2020 (Zenodo)",
        description="Subconjunto en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0] (2009–2020, M >= 3.0) del Catálogo Sísmico Chileno Relocalizado del CSN / Universidad de Chile publicado en Zenodo bajo CC-BY-4.0.",
        agency_name="Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436)",
        agency_url="https://zenodo.org/records/13146436",
        api_endpoint="https://zenodo.org/api/records/13146436",
        license_spdx="CC-BY-4.0",
        license_url="https://creativecommons.org/licenses/by/4.0/",
        attribution_text="Centro Sismológico Nacional (CSN, Universidad de Chile) — Chilean Seismic Catalogue 1982–mid-2020, Potin & Ruiz, Zenodo DOI 10.5281/zenodo.13146436 (CC BY 4.0)",
        region_scope="Chile (Arica, Tarapacá, Antofagasta — frontera occidental con Potosí y Oruro)",
        accrual_periodicity=None,
        min_magnitude_note="Archivo histórico relocalizado cerrado (`2009–2020`, `M >= 3.0`) en `[-75.0, -28.0, -52.0, -5.0]`; para 2021–presente las soluciones CSN llegan vía `bundles/emsc` y `bundles/isc`.",
    ),
}


def classify_error(exc: BaseException) -> str:
    """Clasifica una excepción de extracción en una categoría operativa canónica."""
    seen: set[int] = set()
    cur: BaseException | None = exc
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        # Evaluar Timeout antes que ConnectionError: ConnectTimeout hereda de ambos en requests.
        if isinstance(cur, (requests.exceptions.Timeout, TimeoutError, socket.timeout)):
            return "network_timeout"
        if isinstance(cur, requests.exceptions.HTTPError):
            resp = getattr(cur, "response", None)
            code = getattr(resp, "status_code", None) if resp is not None else None
            if isinstance(code, int):
                if 500 <= code < 600:
                    return "http_5xx"
                if 400 <= code < 500:
                    return "http_4xx"
            return "unknown_error"
        if isinstance(cur, (requests.exceptions.ConnectionError, requests.exceptions.ChunkedEncodingError)):
            return "connection_error"
        if isinstance(
            cur,
            (
                ValueError,
                KeyError,
                json.JSONDecodeError,
                zipfile.BadZipFile,
                gzip.BadGzipFile,
                zlib.error,
                EOFError,
                UnicodeDecodeError,
                pd.errors.ParserError,
                pd.errors.EmptyDataError,
                requests.exceptions.ContentDecodingError,
            ),
        ):
            return "parse_error"
        cur = cur.__cause__
    return "unknown_error"


def _format_error_message(exc: BaseException, max_len: int = 400) -> str:
    raw = f"{type(exc).__name__}: {exc}".replace("\r", " ").replace("\n", " ").strip()
    if len(raw) > max_len:
        return raw[: max_len - 3].rstrip() + "..."
    return raw


def _ensure_utc(dt: datetime.datetime) -> datetime.datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=datetime.timezone.utc)
    return dt.astimezone(datetime.timezone.utc)


def _format_utc_iso(dt: datetime.datetime) -> str:
    return _ensure_utc(dt).strftime("%Y-%m-%dT%H:%M:%SZ")


def _http_get(
    url: str,
    *,
    params: dict[str, Any] | None = None,
    connect_timeout: float = DEFAULT_CONNECT_TIMEOUT,
    read_timeout: float = DEFAULT_READ_TIMEOUT,
    timeout: float | tuple[float, float] | None = None,
    retries: int = DEFAULT_RETRIES,
    backoff_base: float = DEFAULT_BACKOFF_BASE,
    session: requests.Session | None = None,
) -> requests.Response:
    if timeout is not None:
        if isinstance(timeout, tuple):
            req_timeout: tuple[float, float] = (float(timeout[0]), float(timeout[1]))
        else:
            req_timeout = (min(float(connect_timeout), float(timeout)), float(timeout))
    else:
        req_timeout = (float(connect_timeout), float(read_timeout))

    attempts = max(1, int(retries))
    requester = session if session is not None else requests
    last_exc: Exception | None = None

    for attempt in range(1, attempts + 1):
        try:
            resp = requester.get(
                url,
                params=params,
                timeout=req_timeout,
                headers={"User-Agent": USER_AGENT},
            )
            if resp.status_code in (200, 204):
                return resp
            if resp.status_code in RETRYABLE_HTTP_STATUSES:
                last_exc = requests.HTTPError(f"HTTP {resp.status_code} en {url}", response=resp)
                if attempt < attempts:
                    delay = backoff_base * (2 ** (attempt - 1)) + random.uniform(0.2, 1.2)
                    logging.warning(
                        "HTTP %d en %s (intento %d/%d); reintentando en %.2fs",
                        resp.status_code,
                        url,
                        attempt,
                        attempts,
                        delay,
                    )
                    time.sleep(delay)
                    continue
                raise last_exc
            # Errores 4xx determinísticos (400/401/403/404, etc.) no se reintentan.
            resp.raise_for_status()
            return resp
        except requests.HTTPError:
            raise
        except (
            requests.exceptions.ConnectTimeout,
            requests.exceptions.ReadTimeout,
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError,
        ) as exc:
            last_exc = exc
            if attempt < attempts:
                delay = backoff_base * (2 ** (attempt - 1)) + random.uniform(0.2, 1.2)
                logging.warning(
                    "%s en %s (intento %d/%d); reintentando en %.2fs",
                    type(exc).__name__,
                    url,
                    attempt,
                    attempts,
                    delay,
                )
                time.sleep(delay)
                continue
            raise

    assert last_exc is not None
    raise last_exc


def _clean_text(val: Any) -> str:
    if val is None:
        return ""
    s = str(val).replace("\r", " ").replace("\n", " ").replace("\u00ad", "").strip()
    return s


def _normalize_utc_str(raw: str) -> str | None:
    s = _clean_text(raw)
    if not s:
        return None
    s = s.replace("T", " ").rstrip("Z")
    # Eliminar fracción de segundos para formato canónico YYYY-MM-DD HH:MM:SS
    if "." in s:
        s = s.split(".", 1)[0]
    try:
        dt = datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        try:
            ts = pd.to_datetime(raw, utc=True, errors="coerce")
            if pd.isna(ts):
                return None
            return ts.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            return None


def _event_url(slug: str, event_id: str) -> str:
    if slug == "usgs":
        return f"https://earthquake.usgs.gov/earthquakes/eventpage/{event_id}"
    if slug == "emsc":
        return f"https://www.seismicportal.eu/fdsnws/event/1/query?eventid={event_id}"
    if slug == "gfz":
        return f"https://geofon.gfz.de/eqinfo/event.php?id={event_id}"
    if slug == "usp_br":
        return f"https://moho.iag.usp.br/eq/event/{event_id}"
    if slug == "isc":
        return f"https://www.isc.ac.uk/cgi-bin/web-db-run?event_id={event_id}&out_format=ISF2&request=COMPREHENSIVE"
    if slug == "gcmt":
        return "https://www.globalcmt.org/CMTsearch.html"
    if slug == "csn_cl":
        return "https://zenodo.org/records/13146436"
    return SOURCE_SPECS[slug].agency_url


def _max_event_dt_from_df(df: pd.DataFrame) -> datetime.datetime | None:
    if df.empty or "fecha_hora_utc" not in df.columns:
        return None
    parsed = pd.to_datetime(df["fecha_hora_utc"], utc=True, errors="coerce").dropna()
    if parsed.empty:
        return None
    return _ensure_utc(parsed.max().to_pydatetime())


def _latest_event_iso_from_df(df: pd.DataFrame) -> str | None:
    max_dt = _max_event_dt_from_df(df)
    return _format_utc_iso(max_dt) if max_dt is not None else None


def _inspect_existing_csv(existing_csv: Path) -> tuple[int | None, datetime.datetime | None, str | None]:
    if not existing_csv.is_file():
        return None, None, None
    try:
        df = pd.read_csv(existing_csv, usecols=["fecha_hora_utc"], dtype={"fecha_hora_utc": str})
    except Exception:
        try:
            df = pd.read_csv(existing_csv)
        except Exception:
            return None, None, None
    row_count = len(df)
    max_dt = _max_event_dt_from_df(df)
    latest_iso = _format_utc_iso(max_dt) if max_dt is not None else None
    return row_count, max_dt, latest_iso


def _read_existing_event_ids(existing_csv: Path) -> set[str]:
    if not existing_csv.is_file():
        return set()
    try:
        df = pd.read_csv(existing_csv, usecols=["evento_id_agencia"], dtype={"evento_id_agencia": str})
        return set(df["evento_id_agencia"].dropna().astype(str))
    except Exception:
        return set()


def _chunk_date_range(
    start_date: datetime.date,
    end_date: datetime.date,
    *,
    max_chunk_days: int = MAX_INCREMENTAL_CHUNK_DAYS,
) -> list[tuple[str, str]]:
    if end_date <= start_date:
        end_date = start_date + datetime.timedelta(days=1)
    windows: list[tuple[str, str]] = []
    cur = start_date
    step = datetime.timedelta(days=max(1, max_chunk_days))
    while cur < end_date:
        nxt = min(cur + step, end_date)
        windows.append((cur.strftime("%Y-%m-%d"), nxt.strftime("%Y-%m-%d")))
        cur = nxt
    return windows


def compute_fdsn_windows(
    slug: str,
    *,
    start_year: int,
    end_dt: datetime.datetime,
    mode: str,
    last_event_dt: datetime.datetime | None = None,
) -> list[tuple[str, str]]:
    """Calcula ventanas de consulta FDSNWS con recuperación automática por watermark en modo incremental."""
    end_utc = _ensure_utc(end_dt)
    end_date = (end_utc + datetime.timedelta(days=1)).date()
    min_allowed_dt = datetime.datetime(start_year, 1, 1, tzinfo=datetime.timezone.utc)

    if mode == "incremental" and last_event_dt is not None:
        last_utc = _ensure_utc(last_event_dt)
        default_start = end_utc - datetime.timedelta(days=INCREMENTAL_LOOKBACK_DAYS)
        watermark_start = last_utc - datetime.timedelta(days=WATERMARK_OVERLAP_DAYS)
        window_start_dt = min(default_start, watermark_start)
        if window_start_dt < min_allowed_dt:
            window_start_dt = min_allowed_dt
        return _chunk_date_range(
            window_start_dt.date(),
            end_date,
            max_chunk_days=MAX_INCREMENTAL_CHUNK_DAYS,
        )

    if mode == "incremental":
        # Sin CSV previo o sin watermark válido: cubrir desde start_year-01-01 en chunks <= 365 días.
        return _chunk_date_range(
            min_allowed_dt.date(),
            end_date,
            max_chunk_days=MAX_INCREMENTAL_CHUNK_DAYS,
        )

    end_year = end_utc.year
    # Para fuentes rápidas con pocos eventos (<15k total) consultar en bloques de 3 años; EMSC/ISC por año
    step = 1 if slug in ("emsc", "isc") else 3
    windows: list[tuple[str, str]] = []
    y = start_year
    while y <= end_year:
        y_next = min(y + step, end_year + 1)
        w_start = f"{y}-01-01"
        w_end = end_date.strftime("%Y-%m-%d") if y_next > end_year else f"{y_next}-01-01"
        windows.append((w_start, w_end))
        y = y_next
    return windows


def _parse_fdsn_text(slug: str, text: str, captured_at: str) -> list[dict[str, Any]]:
    spec = SOURCE_SPECS[slug]
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        return []

    if "|" not in lines[0]:
        raise ValueError(f"Respuesta FDSN inválida para {slug} (encabezado sin separador '|'): {lines[0][:120]}")

    header_line = lines[0].lstrip("#").strip()
    headers = [h.strip().lower() for h in header_line.split("|")]
    idx = {name: i for i, name in enumerate(headers)}
    has_id = "eventid" in idx or "event_id" in idx
    if not (has_id and "time" in idx and "latitude" in idx and "longitude" in idx):
        raise ValueError(f"Encabezado FDSN incompleto para {slug}: {headers[:8]}")

    def get_col(parts: list[str], *aliases: str) -> str:
        for a in aliases:
            pos = idx.get(a.lower())
            if pos is not None and pos < len(parts):
                return _clean_text(parts[pos])
        return ""

    rows: list[dict[str, Any]] = []
    for ln in lines[1:]:
        if ln.startswith("#"):
            continue
        parts = ln.split("|")
        ev_id = get_col(parts, "eventid", "event_id")
        utc_str = _normalize_utc_str(get_col(parts, "time"))
        lat_s = get_col(parts, "latitude")
        lon_s = get_col(parts, "longitude")
        if not ev_id or not utc_str or not lat_s or not lon_s:
            continue
        try:
            lat = round(float(lat_s), 5)
            lon = round(float(lon_s), 5)
        except ValueError:
            continue
        if not (MIN_LAT <= lat <= MAX_LAT and MIN_LON <= lon <= MAX_LON):
            continue

        depth_s = get_col(parts, "depth/km", "depth")
        mag_s = get_col(parts, "magnitude")
        depth = None
        if depth_s:
            try:
                d_val = round(float(depth_s), 3)
                if -10.0 <= d_val <= 800.0:
                    depth = d_val
            except ValueError:
                pass
        mag = None
        if mag_s:
            try:
                m_val = round(float(mag_s), 2)
                if -2.0 <= m_val <= 10.0:
                    mag = m_val
            except ValueError:
                pass

        author = get_col(parts, "author")
        contrib = get_col(parts, "contributor")
        attrib = spec.attribution_text
        if contrib and contrib.upper() not in attrib.upper():
            attrib = f"{attrib} (contribuyente: {contrib})"

        rows.append(
            {
                "agencia_codigo": slug,
                "evento_id_agencia": ev_id,
                "fecha_hora_utc": utc_str,
                "latitud": lat,
                "longitud": lon,
                "profundidad_km": depth,
                "magnitud": mag,
                "tipo_magnitud": get_col(parts, "magtype"),
                "autor_solucion": author,
                "catalogo_origen": get_col(parts, "catalog"),
                "contribuyente_original": contrib,
                "id_contribuyente": get_col(parts, "contributorid"),
                "region_texto": get_col(parts, "eventlocationname"),
                "tipo_evento": get_col(parts, "eventtype") or "earthquake",
                "url_evento": _event_url(slug, ev_id),
                "licencia_origen": spec.license_spdx,
                "atribucion_texto": attrib,
                "capturado_en": captured_at,
            }
        )
    return rows


def extract_fdsn_source(
    slug: str,
    *,
    start_year: int,
    end_dt: datetime.datetime,
    mode: str,
    existing_csv: Path,
    captured_at: str,
    connect_timeout: float = DEFAULT_CONNECT_TIMEOUT,
    read_timeout: float = DEFAULT_READ_TIMEOUT,
    retries: int = DEFAULT_RETRIES,
    session: requests.Session | None = None,
    meta_out: dict[str, Any] | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Extrae eventos vía FDSNWS 1.2 con recuperación por watermark y chunking <= 365 días."""
    spec = SOURCE_SPECS[slug]
    existing_df = pd.DataFrame(columns=FDSN_COLUMNS)
    last_event_dt: datetime.datetime | None = None

    if mode == "incremental" and existing_csv.is_file():
        existing_df = pd.read_csv(existing_csv, dtype={"evento_id_agencia": str, "id_contribuyente": str})
        existing_ids = set(existing_df["evento_id_agencia"].dropna().astype(str))
        last_event_dt = _max_event_dt_from_df(existing_df)
    else:
        existing_ids = _read_existing_event_ids(existing_csv)

    windows = compute_fdsn_windows(
        slug,
        start_year=start_year,
        end_dt=end_dt,
        mode=mode,
        last_event_dt=last_event_dt,
    )

    meta: dict[str, Any] = meta_out if meta_out is not None else {}
    meta.update(
        {
            "window_start": windows[0][0],
            "window_end": windows[-1][1],
            "fetched_rows": 0,
            "new_rows": 0,
            "chunks": len(windows),
        }
    )

    all_rows: list[dict[str, Any]] = []
    for w_start, w_end in windows:
        params: dict[str, Any] = {
            "format": "text",
            "minlatitude": MIN_LAT,
            "maxlatitude": MAX_LAT,
            "minlongitude": MIN_LON,
            "maxlongitude": MAX_LON,
        }
        if slug == "emsc":
            params["start"] = w_start
            params["end"] = w_end
            params["minmag"] = 3.0
            params["limit"] = 20000
        else:
            params["starttime"] = w_start
            params["endtime"] = w_end
            params["nodata"] = 204
            if slug == "usgs":
                params["eventtype"] = "earthquake"
                params["limit"] = 20000
            elif slug == "isc":
                params["minmagnitude"] = 3.5

        resp = _http_get(
            spec.api_endpoint,
            params=params,
            connect_timeout=connect_timeout,
            read_timeout=read_timeout,
            retries=retries,
            session=session,
        )
        if resp.status_code == 204 or not resp.text.strip():
            logging.info("[%s] %s..%s: 0 eventos", slug, w_start, w_end)
            continue
        batch = _parse_fdsn_text(slug, resp.text, captured_at)
        logging.info("[%s] %s..%s: %d eventos", slug, w_start, w_end, len(batch))
        all_rows.extend(batch)
        if len(windows) > 1:
            time.sleep(0.25)

    new_df = pd.DataFrame(all_rows, columns=FDSN_COLUMNS)
    fetched_ids = set(new_df["evento_id_agencia"].dropna().astype(str)) if not new_df.empty else set()
    new_rows_count = len(fetched_ids - existing_ids)

    if not existing_df.empty and not new_df.empty:
        combined = pd.concat([new_df, existing_df], ignore_index=True)
    elif not new_df.empty:
        combined = new_df
    else:
        combined = existing_df

    combined = combined.drop_duplicates(subset=["evento_id_agencia"], keep="first")
    combined = combined.sort_values(by=["fecha_hora_utc", "evento_id_agencia"], ascending=[False, False]).reset_index(drop=True)

    meta["fetched_rows"] = len(all_rows)
    meta["new_rows"] = new_rows_count
    return combined[FDSN_COLUMNS], meta


def _parse_ndk_text(text: str, start_year: int, captured_at: str) -> list[dict[str, Any]]:
    if text.lstrip().startswith("<"):
        raise ValueError("Respuesta HTML inesperada en lugar de catálogo .ndk de Global CMT")
    spec = SOURCE_SPECS["gcmt"]
    raw_lines = [ln.rstrip("\r\n") for ln in text.splitlines() if ln.strip()]
    rows: list[dict[str, Any]] = []
    i = 0
    while i + 4 < len(raw_lines):
        l1, l2, l3, l4, l5 = raw_lines[i : i + 5]
        i += 5
        try:
            ref_cat = l1[0:4].strip()
            date_part = l1[5:15].strip().replace("/", "-")
            time_part = l1[16:26].strip()
            year = int(date_part[:4])
            if year < start_year:
                continue

            # Algunas marcas .ndk usan 60.0 s por redondeo; ajustar de forma segura
            hh, mm, ss_f = time_part.split(":")
            base_dt = datetime.datetime.strptime(f"{date_part} {hh}:{mm}:00", "%Y-%m-%d %H:%M:%S")
            origin_dt = base_dt + datetime.timedelta(seconds=float(ss_f))

            # Preferir coordenadas y profundidad del centroide (línea 3); respaldo en hipocentro (línea 1)
            c_tokens = l3.split()
            lat = round(float(c_tokens[3]), 4)
            lon = round(float(c_tokens[5]), 4)
            depth = round(float(c_tokens[7]), 2)
            if not (MIN_LAT <= lat <= MAX_LAT and MIN_LON <= lon <= MAX_LON):
                continue

            ev_id = l2[0:16].strip()
            region = l1[56:80].strip()

            exp = int(l4.split()[0])
            l5_tokens = l5.split()
            m0_mantissa = float(l5_tokens[-7])
            m0 = m0_mantissa * (10.0 ** exp)
            mw = round((2.0 / 3.0) * (math.log10(m0) - 16.1), 2) if m0 > 0 else None
            strike1, dip1, rake1 = int(l5_tokens[-6]), int(l5_tokens[-5]), int(l5_tokens[-4])
            strike2, dip2, rake2 = int(l5_tokens[-3]), int(l5_tokens[-2]), int(l5_tokens[-1])

            rows.append(
                {
                    "agencia_codigo": "gcmt",
                    "evento_id_agencia": ev_id,
                    "fecha_hora_utc": origin_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    "latitud": lat,
                    "longitud": lon,
                    "profundidad_km": depth if -10.0 <= depth <= 800.0 else None,
                    "magnitud": mw,
                    "tipo_magnitud": "Mw",
                    "autor_solucion": "GCMT",
                    "catalogo_origen": ref_cat or "GCMT",
                    "contribuyente_original": "GCMT",
                    "id_contribuyente": ev_id,
                    "region_texto": region,
                    "tipo_evento": "earthquake",
                    "url_evento": _event_url("gcmt", ev_id),
                    "licencia_origen": spec.license_spdx,
                    "atribucion_texto": spec.attribution_text,
                    "capturado_en": captured_at,
                    "momento_escalar_dyn_cm": float(f"{m0:.4e}"),
                    "strike_1": strike1,
                    "dip_1": dip1,
                    "rake_1": rake1,
                    "strike_2": strike2,
                    "dip_2": dip2,
                    "rake_2": rake2,
                }
            )
        except Exception:
            continue
    return rows


def extract_gcmt(
    start_year: int,
    mode: str,
    existing_csv: Path,
    captured_at: str,
    *,
    end_dt: datetime.datetime | None = None,
    connect_timeout: float = DEFAULT_CONNECT_TIMEOUT,
    read_timeout: float = DEFAULT_READ_TIMEOUT,
    retries: int = DEFAULT_RETRIES,
    session: requests.Session | None = None,
    meta_out: dict[str, Any] | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Extrae tensores de momento Global CMT (archivo histórico .ndk.gz cuando corresponde + Quick CMT)."""
    cols = FDSN_COLUMNS + GCMT_EXTRA_COLUMNS
    end_utc = _ensure_utc(end_dt) if end_dt is not None else datetime.datetime.now(datetime.timezone.utc)
    rows: list[dict[str, Any]] = []
    existing_df = pd.DataFrame(columns=cols)
    last_event_dt: datetime.datetime | None = None
    fetch_historical = True

    if mode == "incremental" and existing_csv.is_file():
        existing_df = pd.read_csv(existing_csv, dtype={"evento_id_agencia": str})
        existing_ids = set(existing_df["evento_id_agencia"].dropna().astype(str))
        last_event_dt = _max_event_dt_from_df(existing_df)
        if last_event_dt is not None and (end_utc - last_event_dt) <= datetime.timedelta(days=GCMT_QUICK_MAX_GAP_DAYS):
            fetch_historical = False
        elif last_event_dt is not None:
            logging.info(
                "[gcmt] Último evento local (%s) tiene > %d días; refrescando también archivo histórico .ndk.gz.",
                _format_utc_iso(last_event_dt),
                GCMT_QUICK_MAX_GAP_DAYS,
            )
    else:
        existing_ids = _read_existing_event_ids(existing_csv)

    window_start = (
        f"{start_year}-01-01"
        if fetch_historical or last_event_dt is None
        else last_event_dt.strftime("%Y-%m-%d")
    )
    window_end = (end_utc + datetime.timedelta(days=1)).strftime("%Y-%m-%d")

    meta: dict[str, Any] = meta_out if meta_out is not None else {}
    meta.update(
        {
            "window_start": window_start,
            "window_end": window_end,
            "fetched_rows": 0,
            "new_rows": 0,
            "used_historical_archive": fetch_historical,
        }
    )

    if fetch_historical:
        logging.info("[gcmt] Descargando archivo histórico %s...", GCMT_HISTORICAL_URL)
        r_hist = _http_get(
            GCMT_HISTORICAL_URL,
            connect_timeout=connect_timeout,
            read_timeout=max(float(read_timeout), 90.0),
            retries=retries,
            session=session,
        )
        hist_text = gzip.decompress(r_hist.content).decode("utf-8", errors="replace")
        rows.extend(_parse_ndk_text(hist_text, start_year, captured_at))

    logging.info("[gcmt] Descargando Quick CMT %s...", GCMT_QUICK_URL)
    r_quick = _http_get(
        GCMT_QUICK_URL,
        connect_timeout=connect_timeout,
        read_timeout=read_timeout,
        retries=retries,
        session=session,
    )
    rows.extend(_parse_ndk_text(r_quick.text, start_year, captured_at))

    new_df = pd.DataFrame(rows, columns=cols)
    fetched_ids = set(new_df["evento_id_agencia"].dropna().astype(str)) if not new_df.empty else set()
    new_rows_count = len(fetched_ids - existing_ids)

    if not existing_df.empty and not new_df.empty:
        combined = pd.concat([new_df, existing_df], ignore_index=True)
    elif not new_df.empty:
        combined = new_df
    else:
        combined = existing_df

    combined = combined.drop_duplicates(subset=["evento_id_agencia"], keep="first")
    combined = combined.sort_values(by=["fecha_hora_utc", "evento_id_agencia"], ascending=[False, False]).reset_index(drop=True)
    for int_col in ("strike_1", "dip_1", "rake_1", "strike_2", "dip_2", "rake_2"):
        combined[int_col] = pd.to_numeric(combined[int_col], errors="coerce").astype("Int64")

    meta["fetched_rows"] = len(rows)
    meta["new_rows"] = new_rows_count
    return combined[cols], meta


def extract_csn_zenodo(
    start_year: int,
    mode: str,
    existing_csv: Path,
    captured_at: str,
    *,
    connect_timeout: float = DEFAULT_CONNECT_TIMEOUT,
    read_timeout: float = DEFAULT_READ_TIMEOUT,
    retries: int = DEFAULT_RETRIES,
    session: requests.Session | None = None,
    meta_out: dict[str, Any] | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Extrae el catálogo relocalizado CSN Chile (Zenodo CC-BY-4.0, 2009–2020, M>=3.0)."""
    meta: dict[str, Any] = meta_out if meta_out is not None else {}
    meta.update(
        {
            "window_start": f"{start_year}-01-01",
            "window_end": "2020-12-31",
            "fetched_rows": 0,
            "new_rows": 0,
            "skipped_unchanged": False,
        }
    )

    if mode == "incremental" and existing_csv.is_file():
        logging.info("[csn_cl] Archivo cerrado Zenodo ya materializado; omitiendo descarga en modo incremental.")
        existing_df = pd.read_csv(existing_csv, dtype={"evento_id_agencia": str, "id_contribuyente": str})[FDSN_COLUMNS]
        meta["skipped_unchanged"] = True
        return existing_df, meta

    existing_ids = _read_existing_event_ids(existing_csv)
    spec = SOURCE_SPECS["csn_cl"]
    rec = _http_get(
        spec.api_endpoint,
        connect_timeout=connect_timeout,
        read_timeout=min(float(read_timeout), 60.0),
        retries=retries,
        session=session,
    ).json()
    zip_url = rec["files"][0]["links"]["self"]
    logging.info("[csn_cl] Descargando archivo Zenodo CC-BY-4.0...")
    zr = _http_get(
        zip_url,
        connect_timeout=connect_timeout,
        read_timeout=max(float(read_timeout), 90.0),
        retries=retries,
        session=session,
    )
    zf = zipfile.ZipFile(io.BytesIO(zr.content))
    target_member = next(n for n in zf.namelist() if n.endswith("CHILE_SEISMICITY_RELOCATED.csv"))
    raw_df = pd.read_csv(io.BytesIO(zf.read(target_member)))

    raw_df = raw_df[
        (raw_df["year"] >= start_year)
        & (raw_df["latitude"].between(MIN_LAT, MAX_LAT))
        & (raw_df["longitude"].between(MIN_LON, MAX_LON))
        & (raw_df["magnitude"].notna())
        & (raw_df["magnitude"] >= 3.0)
    ].copy()

    mag_type_map = {"l": "ML", "w": "Mw", "b": "mb", "s": "Ms", "c": "Mc", "d": "Md"}
    rows: list[dict[str, Any]] = []
    for rec_row in raw_df.itertuples(index=False):
        try:
            idx_num = int(getattr(rec_row, "_0"))
            base_dt = datetime.datetime(
                int(rec_row.year), int(rec_row.month), int(rec_row.day), int(rec_row.hour), int(rec_row.minute), 0
            )
            dt = base_dt + datetime.timedelta(seconds=float(rec_row.seconds))
            lat = round(float(rec_row.latitude), 5)
            lon = round(float(rec_row.longitude), 5)
            depth = round(float(rec_row.depth), 3) if pd.notna(rec_row.depth) else None
            if depth is not None and not (-10.0 <= depth <= 800.0):
                depth = None
            mag = round(float(rec_row.magnitude), 2)
            raw_mt = _clean_text(rec_row.magnitude_type).lower()
            mt = mag_type_map.get(raw_mt, raw_mt.upper() if raw_mt and raw_mt != "xx" else "")
            ev_id = f"csn_reloc_{idx_num}"
            rows.append(
                {
                    "agencia_codigo": "csn_cl",
                    "evento_id_agencia": ev_id,
                    "fecha_hora_utc": dt.strftime("%Y-%m-%d %H:%M:%S"),
                    "latitud": lat,
                    "longitud": lon,
                    "profundidad_km": depth,
                    "magnitud": mag,
                    "tipo_magnitud": mt,
                    "autor_solucion": "CSN-RELOC",
                    "catalogo_origen": "CSN_ZENODO_13146436",
                    "contribuyente_original": "CSN",
                    "id_contribuyente": str(idx_num),
                    "region_texto": "Chile / Frontera Bolivia-Chile (CSN Relocalizado)",
                    "tipo_evento": "earthquake",
                    "url_evento": _event_url("csn_cl", ev_id),
                    "licencia_origen": spec.license_spdx,
                    "atribucion_texto": spec.attribution_text,
                    "capturado_en": captured_at,
                }
            )
        except Exception:
            continue

    df = pd.DataFrame(rows, columns=FDSN_COLUMNS)
    df = df.drop_duplicates(subset=["evento_id_agencia"], keep="first")
    df = df.sort_values(by=["fecha_hora_utc", "evento_id_agencia"], ascending=[False, False]).reset_index(drop=True)

    fetched_ids = set(df["evento_id_agencia"].dropna().astype(str)) if not df.empty else set()
    meta["fetched_rows"] = len(rows)
    meta["new_rows"] = len(fetched_ids - existing_ids)
    return df[FDSN_COLUMNS], meta


def save_and_build_bundle(
    slug: str,
    df: pd.DataFrame,
    *,
    generated_at: str,
    log_date: str,
    bundles_root: Path | None = None,
) -> None:
    spec = SOURCE_SPECS[slug]
    base_bundles = bundles_root if bundles_root is not None else (REPO_ROOT / "bundles")
    bundle_dir = base_bundles / slug
    data_dir = bundle_dir / "data"
    csv_path = data_dir / f"{spec.resource_name}.csv"
    pq_path = data_dir / f"{spec.resource_name}.parquet"

    # Guardia contra sobrescritura destructiva con DataFrame vacío sobre bundle existente con datos.
    if df.empty and csv_path.is_file():
        existing_rows, _, _ = _inspect_existing_csv(csv_path)
        if existing_rows and existing_rows > 0:
            raise ValueError(
                f"[{slug}] Rechazando sobrescritura: DataFrame vacío sobre bundle existente con {existing_rows} eventos."
            )

    data_dir.mkdir(parents=True, exist_ok=True)
    tid = threading.get_ident()
    pid = os.getpid()
    tmp_csv = data_dir / f".{spec.resource_name}.csv.{pid}.{tid}.tmp"
    tmp_pq = data_dir / f".{spec.resource_name}.parquet.{pid}.{tid}.tmp"
    try:
        df.to_csv(tmp_csv, index=False, encoding="utf-8", lineterminator="\n")
        df.to_parquet(tmp_pq, index=False)
        os.replace(tmp_csv, csv_path)
        os.replace(tmp_pq, pq_path)
    except Exception:
        for tmp_path in (tmp_csv, tmp_pq):
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
        raise

    t_min = str(df["fecha_hora_utc"].min()).replace(" ", "T") + "Z" if not df.empty else generated_at
    t_max = str(df["fecha_hora_utc"].max()).replace(" ", "T") + "Z" if not df.empty else generated_at

    write_source_bundle(
        bundle_dir,
        spec,
        row_count=len(df),
        temporal_start=t_min,
        temporal_end=t_max,
        generated_at=generated_at,
        log_date=log_date,
    )
    logging.info("[%s] Bundle ODKN v0.4 materializado en %s (%d eventos, %s .. %s)", slug, bundle_dir, len(df), t_min, t_max)


def resolve_sources(sources: str | list[str]) -> list[str]:
    if isinstance(sources, str):
        raw = sources.strip()
        if raw == "all":
            selected = list(SOURCE_SPECS.keys())
        elif raw == "live":
            selected = list(LIVE_SOURCES)
        else:
            selected = [s.strip() for s in raw.split(",") if s.strip()]
    else:
        selected = [str(s).strip() for s in sources if str(s).strip()]

    # Deduplicar preservando orden
    deduped = list(dict.fromkeys(selected))
    if not deduped:
        raise ValueError("Debe especificar al menos una fuente válida.")
    invalid = [s for s in deduped if s not in SOURCE_SPECS]
    if invalid:
        raise ValueError(f"Fuentes desconocidas: {invalid}. Disponibles: {list(SOURCE_SPECS.keys())}")
    return deduped


def _read_status_file(status_file: Path) -> dict[str, Any]:
    if not status_file.is_file():
        return {}
    try:
        data = json.loads(status_file.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data
        logging.warning("Archivo de estado %s no contiene un objeto JSON; se reiniciará.", status_file)
        return {}
    except Exception as exc:
        logging.warning("No se pudo leer archivo de estado previo %s (%s); se reiniciará.", status_file, exc)
        return {}


def _write_status_file_atomic(status_file: Path, payload: dict[str, Any]) -> None:
    status_file.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, ensure_ascii=False, indent=2).replace("\r\n", "\n").replace("\r", "\n")
    if not serialized.endswith("\n"):
        serialized += "\n"
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=status_file.parent,
            prefix=f".{status_file.name}.",
            suffix=".tmp",
            delete=False,
        ) as fh:
            tmp_path = Path(fh.name)
            fh.write(serialized)
            fh.flush()
        os.replace(tmp_path, status_file)
    except Exception:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def _extract_single_source(
    slug: str,
    *,
    start_year: int,
    end_dt: datetime.datetime,
    mode: str,
    captured_at: str,
    log_date: str,
    connect_timeout: float,
    read_timeout: float,
    retries: int,
    bundles_root: Path,
    prev_entry: dict[str, Any],
) -> tuple[str, dict[str, Any]]:
    spec = SOURCE_SPECS[slug]
    bundle_dir = bundles_root / slug
    existing_csv = bundle_dir / "data" / f"{spec.resource_name}.csv"
    t0 = time.monotonic()
    meta: dict[str, Any] = {}

    try:
        with requests.Session() as session:
            if slug == "gcmt":
                df, meta = extract_gcmt(
                    start_year,
                    mode,
                    existing_csv,
                    captured_at,
                    end_dt=end_dt,
                    connect_timeout=connect_timeout,
                    read_timeout=read_timeout,
                    retries=retries,
                    session=session,
                    meta_out=meta,
                )
            elif slug == "csn_cl":
                df, meta = extract_csn_zenodo(
                    start_year,
                    mode,
                    existing_csv,
                    captured_at,
                    connect_timeout=connect_timeout,
                    read_timeout=read_timeout,
                    retries=retries,
                    session=session,
                    meta_out=meta,
                )
            else:
                df, meta = extract_fdsn_source(
                    slug,
                    start_year=start_year,
                    end_dt=end_dt,
                    mode=mode,
                    existing_csv=existing_csv,
                    captured_at=captured_at,
                    connect_timeout=connect_timeout,
                    read_timeout=read_timeout,
                    retries=retries,
                    session=session,
                    meta_out=meta,
                )

        should_write_bundle = not (
            meta.get("skipped_unchanged")
            and (bundle_dir / "data" / "datapackage.yaml").is_file()
            and (bundle_dir / "index.md").is_file()
        )
        if should_write_bundle:
            save_and_build_bundle(
                slug,
                df,
                generated_at=captured_at,
                log_date=log_date,
                bundles_root=bundles_root,
            )

        duration_sec = round(time.monotonic() - t0, 3)
        recovered = prev_entry.get("status") == "failed"
        if recovered:
            logging.info("[%s] Fuente recuperada tras caída previa (%s).", slug, prev_entry.get("stale_since_utc"))

        entry: dict[str, Any] = {
            "status": "ok",
            "error_category": None,
            "error_message": None,
            "last_attempt_utc": captured_at,
            "last_success_utc": captured_at,
            "stale_since_utc": None,
            "consecutive_failures": 0,
            "recovered_from_outage": recovered,
            "window_start": meta.get("window_start"),
            "window_end": meta.get("window_end"),
            "fetched_rows": int(meta.get("fetched_rows", 0)),
            "new_rows": int(meta.get("new_rows", 0)),
            "total_rows": int(len(df)),
            "latest_event_utc": _latest_event_iso_from_df(df),
            "duration_sec": duration_sec,
        }
        return slug, entry

    except Exception as exc:
        duration_sec = round(time.monotonic() - t0, 3)
        category = classify_error(exc)
        err_msg = _format_error_message(exc)
        logging.error(
            "[%s] Fallo aislado en extracción (%s, %.2fs): %s — bundle local intacto.",
            slug,
            category,
            duration_sec,
            err_msg,
        )

        prev_failed = prev_entry.get("status") == "failed"
        stale_since = (
            prev_entry.get("stale_since_utc")
            if prev_failed and prev_entry.get("stale_since_utc")
            else captured_at
        )
        consecutive_failures = int(prev_entry.get("consecutive_failures") or 0) + 1

        total_rows = prev_entry.get("total_rows")
        latest_event_utc = prev_entry.get("latest_event_utc")
        if total_rows is None or latest_event_utc is None:
            disk_rows, _, disk_latest = _inspect_existing_csv(existing_csv)
            if total_rows is None:
                total_rows = disk_rows
            if latest_event_utc is None:
                latest_event_utc = disk_latest

        entry = {
            "status": "failed",
            "error_category": category,
            "error_message": err_msg,
            "last_attempt_utc": captured_at,
            "last_success_utc": prev_entry.get("last_success_utc"),
            "stale_since_utc": stale_since,
            "consecutive_failures": consecutive_failures,
            "recovered_from_outage": False,
            "window_start": meta.get("window_start"),
            "window_end": meta.get("window_end"),
            "fetched_rows": 0,
            "new_rows": 0,
            "total_rows": total_rows,
            "latest_event_utc": latest_event_utc,
            "duration_sec": duration_sec,
        }
        return slug, entry


def run_extraction(
    *,
    sources: str | list[str] = "all",
    mode: str = "incremental",
    start_year: int = 2009,
    workers: int = DEFAULT_WORKERS,
    connect_timeout: float = DEFAULT_CONNECT_TIMEOUT,
    read_timeout: float = DEFAULT_READ_TIMEOUT,
    retries: int = DEFAULT_RETRIES,
    status_file: Path | str | None = None,
    strict_fail: bool = False,
    bundles_root: Path | None = None,
    now_utc: datetime.datetime | None = None,
) -> tuple[int, dict[str, Any]]:
    """Ejecuta extracción paralela con aislamiento por fuente y genera reporte estructurado.

    Retorna `(exit_code, status_report)` donde `exit_code` es:
      - 0: todas las fuentes seleccionadas tuvieron éxito
      - 2: éxito parcial (al menos una fuente ok y al menos una fallida; 1 si strict_fail=True)
      - 1: fallo total (todas las fuentes seleccionadas fallaron)
    """
    selected = resolve_sources(sources)
    base_bundles = bundles_root if bundles_root is not None else (REPO_ROOT / "bundles")
    resolved_status_file = (
        Path(status_file)
        if status_file is not None
        else (REPO_ROOT / "pipelines" / "sync_status.json")
    )

    run_dt = _ensure_utc(now_utc) if now_utc is not None else datetime.datetime.now(datetime.timezone.utc)
    captured_at = _format_utc_iso(run_dt)
    log_date = run_dt.strftime("%Y-%m-%d")

    prev_report = _read_status_file(resolved_status_file)
    prev_sources_raw = prev_report.get("sources")
    prev_sources: dict[str, dict[str, Any]] = (
        {k: dict(v) for k, v in prev_sources_raw.items() if isinstance(v, dict)}
        if isinstance(prev_sources_raw, dict)
        else {}
    )

    max_workers = max(1, min(int(workers), len(selected)))
    results_by_slug: dict[str, dict[str, Any]] = {}

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_slug = {
            executor.submit(
                _extract_single_source,
                slug,
                start_year=start_year,
                end_dt=run_dt,
                mode=mode,
                captured_at=captured_at,
                log_date=log_date,
                connect_timeout=connect_timeout,
                read_timeout=read_timeout,
                retries=retries,
                bundles_root=base_bundles,
                prev_entry=prev_sources.get(slug, {}),
            ): slug
            for slug in selected
        }
        for future in concurrent.futures.as_completed(future_to_slug):
            slug = future_to_slug[future]
            try:
                res_slug, entry = future.result()
                results_by_slug[res_slug] = entry
            except Exception as exc:
                # Red de seguridad extrema en caso de error inesperado fuera del try/except interno
                logging.exception("[%s] Error inesperado en executor: %s", slug, exc)
                prev_entry = prev_sources.get(slug, {})
                prev_failed = prev_entry.get("status") == "failed"
                results_by_slug[slug] = {
                    "status": "failed",
                    "error_category": classify_error(exc),
                    "error_message": _format_error_message(exc),
                    "last_attempt_utc": captured_at,
                    "last_success_utc": prev_entry.get("last_success_utc"),
                    "stale_since_utc": (
                        prev_entry.get("stale_since_utc")
                        if prev_failed and prev_entry.get("stale_since_utc")
                        else captured_at
                    ),
                    "consecutive_failures": int(prev_entry.get("consecutive_failures") or 0) + 1,
                    "recovered_from_outage": False,
                    "window_start": None,
                    "window_end": None,
                    "fetched_rows": 0,
                    "new_rows": 0,
                    "total_rows": prev_entry.get("total_rows"),
                    "latest_event_utc": prev_entry.get("latest_event_utc"),
                    "duration_sec": 0.0,
                }

    sources_succeeded = [s for s in selected if results_by_slug[s]["status"] == "ok"]
    sources_failed = [s for s in selected if results_by_slug[s]["status"] != "ok"]

    if not sources_failed:
        overall_status = "ok"
        exit_code = 0
    elif sources_succeeded:
        overall_status = "partial_failure"
        exit_code = 1 if strict_fail else 2
    else:
        overall_status = "total_failure"
        exit_code = 1

    # Preservar claves previas (p. ej. "consolidation") y fuentes no seleccionadas en esta ejecución.
    merged_sources = dict(prev_sources)
    for slug in selected:
        merged_sources[slug] = results_by_slug[slug]

    report: dict[str, Any] = {
        k: v
        for k, v in prev_report.items()
        if k
        not in {
            "schema_version",
            "updated_at_utc",
            "mode",
            "overall_status",
            "sources_requested",
            "sources_succeeded",
            "sources_failed",
            "sources",
        }
    }
    status_report: dict[str, Any] = {
        "schema_version": STATUS_SCHEMA_VERSION,
        "updated_at_utc": captured_at,
        "mode": mode,
        "overall_status": overall_status,
        "sources_requested": selected,
        "sources_succeeded": sources_succeeded,
        "sources_failed": sources_failed,
        "sources": merged_sources,
    }
    status_report.update(report)

    _write_status_file_atomic(resolved_status_file, status_report)
    logging.info(
        "Resumen extracción [%s]: ok=%s, fallidas=%s (exit=%d, estado=%s)",
        overall_status,
        sources_succeeded,
        sources_failed,
        exit_code,
        resolved_status_file,
    )
    return exit_code, status_report


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extractor multi-fuente resiliente de catálogos sísmicos abiertos (FDSNWS / Zenodo / GCMT) en bundles ODKN v0.4."
    )
    parser.add_argument(
        "--sources",
        type=str,
        default="all",
        help="Fuentes a extraer: 'all', 'live' (usgs,emsc,gfz,usp_br,isc,gcmt) o lista separada por comas.",
    )
    parser.add_argument(
        "--mode",
        choices=["incremental", "full-refresh"],
        default="incremental",
        help="Modo de extracción ('incremental' o 'full-refresh').",
    )
    parser.add_argument(
        "--start-year",
        type=int,
        default=2009,
        help="Año inicial de cobertura histórica (por defecto 2009, alineado con OSC).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=DEFAULT_WORKERS,
        help=f"Número máximo de hilos en paralelo por fuente (por defecto {DEFAULT_WORKERS}).",
    )
    parser.add_argument(
        "--connect-timeout",
        type=float,
        default=DEFAULT_CONNECT_TIMEOUT,
        help=f"Timeout de conexión HTTP en segundos (por defecto {DEFAULT_CONNECT_TIMEOUT:g}).",
    )
    parser.add_argument(
        "--read-timeout",
        type=float,
        default=DEFAULT_READ_TIMEOUT,
        help=f"Timeout de lectura HTTP en segundos (por defecto {DEFAULT_READ_TIMEOUT:g}).",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=DEFAULT_RETRIES,
        help=f"Intentos HTTP totales por solicitud ante errores transitorios (por defecto {DEFAULT_RETRIES}).",
    )
    parser.add_argument(
        "--status-file",
        type=Path,
        default=REPO_ROOT / "pipelines" / "sync_status.json",
        help="Ruta del reporte JSON de estado de sincronización (por defecto pipelines/sync_status.json).",
    )
    parser.add_argument(
        "--strict-fail",
        action="store_true",
        help="Si se activa, retorna código de salida 1 (en lugar de 2) ante cualquier fallo parcial.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    exit_code, _ = run_extraction(
        sources=args.sources,
        mode=args.mode,
        start_year=args.start_year,
        workers=args.workers,
        connect_timeout=args.connect_timeout,
        read_timeout=args.read_timeout,
        retries=args.retries,
        status_file=args.status_file,
        strict_fail=args.strict_fail,
    )
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
