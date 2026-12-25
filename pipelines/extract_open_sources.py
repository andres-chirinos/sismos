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
import datetime
import gzip
import io
import logging
import math
import sys
import time
import zipfile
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


def _http_get(url: str, *, params: dict[str, Any] | None = None, timeout: int = 45, retries: int = 3) -> requests.Response:
    last_exc: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(
                url,
                params=params,
                timeout=timeout,
                headers={"User-Agent": USER_AGENT},
            )
            if resp.status_code in (200, 204):
                return resp
            if resp.status_code in (429, 500, 502, 503, 504):
                time.sleep(2.0 * attempt)
                continue
            resp.raise_for_status()
            return resp
        except Exception as exc:
            last_exc = exc
            time.sleep(2.0 * attempt)
    raise RuntimeError(f"Error HTTP en {url}: {last_exc}")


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


def _parse_fdsn_text(slug: str, text: str, captured_at: str) -> list[dict[str, Any]]:
    spec = SOURCE_SPECS[slug]
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        return []

    header_line = lines[0].lstrip("#").strip()
    headers = [h.strip().lower() for h in header_line.split("|")]
    idx = {name: i for i, name in enumerate(headers)}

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
) -> pd.DataFrame:
    """Extrae eventos vía FDSNWS 1.2 (en chunks anuales o ventana incremental de 45 días)."""
    spec = SOURCE_SPECS[slug]
    existing_df = pd.DataFrame(columns=FDSN_COLUMNS)
    if mode == "incremental" and existing_csv.is_file():
        existing_df = pd.read_csv(existing_csv, dtype={"evento_id_agencia": str, "id_contribuyente": str})
        window_start = (end_dt - datetime.timedelta(days=45)).strftime("%Y-%m-%d")
        windows = [(window_start, (end_dt + datetime.timedelta(days=1)).strftime("%Y-%m-%d"))]
    else:
        end_year = end_dt.year
        # Para fuentes rápidas con pocos eventos (<15k total) consultar en bloques de 3 años; EMSC/ISC por año
        step = 1 if slug in ("emsc", "isc") else 3
        windows = []
        y = start_year
        while y <= end_year:
            y_next = min(y + step, end_year + 1)
            w_start = f"{y}-01-01"
            w_end = (end_dt + datetime.timedelta(days=1)).strftime("%Y-%m-%d") if y_next > end_year else f"{y_next}-01-01"
            windows.append((w_start, w_end))
            y = y_next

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

        resp = _http_get(spec.api_endpoint, params=params, timeout=60)
        if resp.status_code == 204 or not resp.text.strip():
            logging.info("[%s] %s..%s: 0 eventos", slug, w_start, w_end)
            continue
        batch = _parse_fdsn_text(slug, resp.text, captured_at)
        logging.info("[%s] %s..%s: %d eventos", slug, w_start, w_end, len(batch))
        all_rows.extend(batch)
        time.sleep(0.25)

    new_df = pd.DataFrame(all_rows, columns=FDSN_COLUMNS)
    if not existing_df.empty and not new_df.empty:
        combined = pd.concat([new_df, existing_df], ignore_index=True)
    elif not new_df.empty:
        combined = new_df
    else:
        combined = existing_df

    combined = combined.drop_duplicates(subset=["evento_id_agencia"], keep="first")
    combined = combined.sort_values(by=["fecha_hora_utc", "evento_id_agencia"], ascending=[False, False]).reset_index(drop=True)
    return combined[FDSN_COLUMNS]


def _parse_ndk_text(text: str, start_year: int, captured_at: str) -> list[dict[str, Any]]:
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


def extract_gcmt(start_year: int, mode: str, existing_csv: Path, captured_at: str) -> pd.DataFrame:
    """Extrae tensores de momento Global CMT (archivo histórico + Quick CMT)."""
    cols = FDSN_COLUMNS + GCMT_EXTRA_COLUMNS
    rows: list[dict[str, Any]] = []
    existing_df = pd.DataFrame(columns=cols)
    if mode == "incremental" and existing_csv.is_file():
        existing_df = pd.read_csv(existing_csv, dtype={"evento_id_agencia": str})
    else:
        hist_url = "https://www.ldeo.columbia.edu/~gcmt/projects/CMT/catalog/jan76_dec25.ndk.gz"
        logging.info("[gcmt] Descargando archivo histórico %s...", hist_url)
        r_hist = _http_get(hist_url, timeout=90)
        hist_text = gzip.decompress(r_hist.content).decode("utf-8", errors="replace")
        rows.extend(_parse_ndk_text(hist_text, start_year, captured_at))

    quick_url = "https://www.ldeo.columbia.edu/~gcmt/projects/CMT/catalog/NEW_QUICK/qcmt.ndk"
    logging.info("[gcmt] Descargando Quick CMT %s...", quick_url)
    r_quick = _http_get(quick_url, timeout=60)
    rows.extend(_parse_ndk_text(r_quick.text, start_year, captured_at))

    new_df = pd.DataFrame(rows, columns=cols)
    combined = pd.concat([new_df, existing_df], ignore_index=True) if not existing_df.empty else new_df
    combined = combined.drop_duplicates(subset=["evento_id_agencia"], keep="first")
    combined = combined.sort_values(by=["fecha_hora_utc", "evento_id_agencia"], ascending=[False, False]).reset_index(drop=True)
    for int_col in ("strike_1", "dip_1", "rake_1", "strike_2", "dip_2", "rake_2"):
        combined[int_col] = pd.to_numeric(combined[int_col], errors="coerce").astype("Int64")
    return combined[cols]


def extract_csn_zenodo(start_year: int, mode: str, existing_csv: Path, captured_at: str) -> pd.DataFrame:
    """Extrae el catálogo relocalizado CSN Chile (Zenodo CC-BY-4.0, 2009–2020, M>=3.0)."""
    if mode == "incremental" and existing_csv.is_file():
        logging.info("[csn_cl] Archivo cerrado Zenodo ya materializado; omitiendo descarga en modo incremental.")
        return pd.read_csv(existing_csv, dtype={"evento_id_agencia": str, "id_contribuyente": str})[FDSN_COLUMNS]

    spec = SOURCE_SPECS["csn_cl"]
    rec = _http_get(spec.api_endpoint, timeout=30).json()
    zip_url = rec["files"][0]["links"]["self"]
    logging.info("[csn_cl] Descargando archivo Zenodo CC-BY-4.0...")
    zr = _http_get(zip_url, timeout=90)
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
    return df[FDSN_COLUMNS]


def save_and_build_bundle(slug: str, df: pd.DataFrame, *, generated_at: str, log_date: str) -> None:
    spec = SOURCE_SPECS[slug]
    bundle_dir = REPO_ROOT / "bundles" / slug
    data_dir = bundle_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    csv_path = data_dir / f"{spec.resource_name}.csv"
    pq_path = data_dir / f"{spec.resource_name}.parquet"

    df.to_csv(csv_path, index=False, encoding="utf-8", lineterminator="\n")
    df.to_parquet(pq_path, index=False)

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


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extractor multi-fuente de catálogos sísmicos abiertos (FDSNWS / Zenodo / GCMT) en bundles ODKN v0.4."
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
    args = parser.parse_args()

    if args.sources == "all":
        selected = list(SOURCE_SPECS.keys())
    elif args.sources == "live":
        selected = ["usgs", "emsc", "gfz", "usp_br", "isc", "gcmt"]
    else:
        selected = [s.strip() for s in args.sources.split(",") if s.strip()]
        invalid = [s for s in selected if s not in SOURCE_SPECS]
        if invalid:
            raise ValueError(f"Fuentes desconocidas: {invalid}. Disponibles: {list(SOURCE_SPECS.keys())}")

    now_utc = datetime.datetime.now(datetime.timezone.utc)
    captured_at = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    log_date = now_utc.strftime("%Y-%m-%d")

    for slug in selected:
        spec = SOURCE_SPECS[slug]
        existing_csv = REPO_ROOT / "bundles" / slug / "data" / f"{spec.resource_name}.csv"
        if slug == "gcmt":
            df = extract_gcmt(args.start_year, args.mode, existing_csv, captured_at)
        elif slug == "csn_cl":
            df = extract_csn_zenodo(args.start_year, args.mode, existing_csv, captured_at)
        else:
            df = extract_fdsn_source(
                slug,
                start_year=args.start_year,
                end_dt=now_utc,
                mode=args.mode,
                existing_csv=existing_csv,
                captured_at=captured_at,
            )
        save_and_build_bundle(slug, df, generated_at=captured_at, log_date=log_date)


if __name__ == "__main__":
    main()
