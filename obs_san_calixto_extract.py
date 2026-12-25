#!/usr/bin/env python3
"""Extracción y actualización autónoma del catálogo y acervos del Observatorio San Calixto (Bolivia).

Este script opera como pipeline soberano de extracción para el repositorio `sismos`
sobre el portal WordPress vigente (`https://osc.org.bo/`), cumpliendo con la especificación
de datos abiertos ODKN v0.4 sobre OKF v0.3.

El archivo histórico legado `data/sismology_historica.{csv,parquet}` está congelado y
NUNCA es modificado por este script.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import html as html_lib
import json
import logging
import os
import random
import re
import shutil
import subprocess
import sys
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urljoin, urlparse

import pandas as pd
import requests
import yaml
from bs4 import BeautifulSoup
from tqdm.auto import tqdm

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

REPO_ROOT = Path(__file__).resolve().parent
OSC_BUNDLE_ROOT = REPO_ROOT / "bundles" / "osc"
BASE_URL = "https://osc.org.bo"
LEGACY_DETAIL_TEMPLATE = "https://www.osc.org.bo/index.php?option=com_content&view=article&id=50&ID={id_evento}"
AJAX_URL = f"{BASE_URL}/wp-admin/admin-ajax.php"
SISMICIDAD_URL = f"{BASE_URL}/sismicidad/"
DETALLE_SISMO_URL = f"{BASE_URL}/detalle-sismo/"
DETALLE_AUTO_URL = f"{BASE_URL}/detalle-auto/"
HELIS_URL = f"{BASE_URL}/helis/"
DOCUMENTACION_URL = f"{BASE_URL}/documentacion/"
PUBLICACIONES_URL = f"{BASE_URL}/publicaciones/"
CULTURA_URL = f"{BASE_URL}/cultura/"
NBDS_URL = f"{BASE_URL}/norma-boliviana-de-diseno-sismico/"
PSHBO_URL = f"{BASE_URL}/mapa-de-amenaza-sismica-probabilistca/"

BOLIVIA_TZ = datetime.timezone(datetime.timedelta(hours=-4))

# Nota: el servidor nginx del OSC devuelve 403 ante User-Agents con URLs/marcadores de bot.
# Se conserva exactamente la cabecera User-Agent operativa histórica del repositorio (sin Host fijo).
DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:149.0) Gecko/20100101 Firefox/149.0",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-BO,es;q=0.9,en;q=0.5",
    "Connection": "keep-alive",
}

DEFAULT_DATASETS = (
    "sismology",
    "sismology_preliminar",
    "registros_helicorders",
    "publicaciones_osc",
)
ALL_ACTIVE_DATASETS = (
    "sismology",
    "sismology_preliminar",
    "estaciones_sismicas",
    "registros_helicorders",
    "publicaciones_osc",
    "glosario_sismico",
)

FROZEN_DATASETS = frozenset({"sismology_historica"})

TARGET_COLUMNS = [
    "id_evento",
    "enlace_detalle",
    "enlace_detalle_legado",
    "magnitud",
    "region_base",
    "profundidad",
    "intensidad_mm",
    "distancia_epicentral",
    "observaciones",
    "informe_sismico_id",
    "latitud",
    "longitud",
    "fecha_hora_registro",
    "fecha_hora_utc",
    "fuente",
    "capturado_en",
]

PRELIM_COLUMNS = [
    "id_preliminar",
    "enlace_detalle",
    "magnitud",
    "region_base",
    "profundidad",
    "intensidad_mm",
    "distancia_epicentral",
    "observaciones",
    "latitud",
    "longitud",
    "fecha_hora_registro",
    "fecha_hora_utc",
    "estado_etiqueta",
    "fuente",
    "capturado_en",
]

ESTACIONES_COLUMNS = [
    "codigo_estacion",
    "prefijo_fdsn",
    "region",
    "tipo_sensor",
    "canales",
    "transmision",
    "caracteristicas",
    "latitud",
    "longitud",
    "url_foto",
    "url_pagina",
    "fuente",
    "capturado_en",
]

HELICORDER_COLUMNS = [
    "registro_id",
    "codigo_estacion",
    "fecha_sismograma",
    "prefijo_fdsn",
    "url_gif",
    "http_status",
    "content_length_bytes",
    "content_type",
    "last_modified",
    "capturado_en",
]

PUBLICACIONES_COLUMNS = [
    "id_publicacion",
    "tipo_documento",
    "anio",
    "mes",
    "titulo",
    "resumen",
    "fecha_publicacion",
    "id_evento_relacionado",
    "url_pagina",
    "url_pdf",
    "url_portada",
    "content_length_bytes",
    "http_status",
    "fuente",
    "capturado_en",
]

GLOSARIO_COLUMNS = [
    "slug",
    "letra",
    "termino",
    "definicion",
    "url_fuente",
    "fuente",
    "capturado_en",
]

SPANISH_MONTHS = {
    "enero": 1,
    "febrero": 2,
    "marzo": 3,
    "abril": 4,
    "mayo": 5,
    "junio": 6,
    "julio": 7,
    "agosto": 8,
    "septiembre": 9,
    "setiembre": 9,
    "octubre": 10,
    "noviembre": 11,
    "diciembre": 12,
}

# Patrones de saneamiento IPI exigidos por ODKN scan_ipi()
_HTML_COMMENT_RE = re.compile(r"<!--(?:(?!<!--).)*?-->", re.DOTALL)
_IPI_CHARS_RE = re.compile(
    r"[\u00AD\uFEFF\u200B-\u200D\u202A-\u202E\u2066-\u2069\U000E0000-\U000E007F]"
)
_WAF_MARKER_RE = re.compile(
    r"(?:cf-challenge|cf-turnstile|g-recaptcha|h-captcha|just a moment\.\.\.|"
    r"attention required!\s*\|\s*cloudflare|enable javascript and cookies to continue|"
    r"<title>\s*403 forbidden\s*</title>|<title>\s*429 too many requests\s*</title>)",
    re.IGNORECASE,
)

# Expresiones regulares de parseo
_SPANISH_DT_RE = re.compile(
    r"(\d{1,2})\s+de\s+([a-záéíóúñ]+)\s+de\s+(\d{4}),?\s+(\d{1,2}):(\d{2}):(\d{2})",
    re.IGNORECASE,
)
_SPANISH_DATE_RE = re.compile(
    r"(\d{1,2})\s+de\s+([a-záéíóúñ]+)\s+de\s+(\d{4})",
    re.IGNORECASE,
)
_NUM_RE = re.compile(r"[-+]?\d+(?:\.\d+)?")
_NONCE_RE = re.compile(r'var\s+osc_ajax\s*=\s*\{[^}]*"nonce"\s*:\s*"([a-fA-F0-9]+)"')
_HELI_PREFIX_RE = re.compile(r"/([^/]+)\.\d{10}\.gif(?:[?#]|$)", re.IGNORECASE)
_JS_LAT_RE = re.compile(r"\bvar\s+lat\s*=\s*([-+]?\d+(?:\.\d+)?)\s*;")
_JS_LNG_RE = re.compile(r"\bvar\s+lng\s*=\s*([-+]?\d+(?:\.\d+)?)\s*;")

_thread_local = threading.local()
_global_session_lock = threading.Lock()
_active_sessions: list[requests.Session] = []
_waf_abort_event = threading.Event()


class WAFBlockError(RuntimeError):
    """Error fatal cuando el portal devuelve un bloqueo HTTP 403/429, CAPTCHA o reto WAF."""


def sanitize_ipi_text(value: Any, *, preserve_newlines: bool = False) -> str:
    """Sanea texto extraído eliminando caracteres IPI peligrosos y comentarios HTML anidados."""
    if value is None:
        return ""
    text = html_lib.unescape(str(value))
    text = _IPI_CHARS_RE.sub("", text)
    while True:
        cleaned = _HTML_COMMENT_RE.sub("", text)
        if cleaned == text:
            break
        text = cleaned
    text = text.replace("\xa0", " ").replace("\r\n", "\n").replace("\r", "\n")
    if preserve_newlines:
        lines = [re.sub(r"[ \t\f\v]+", " ", ln).strip() for ln in text.split("\n")]
        return "\n".join(ln for ln in lines if ln)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def slugify_ascii(text: str) -> str:
    """Convierte un texto a identificador ASCII en minúsculas compatible con `^[a-z0-9][a-z0-9_-]*$`."""
    cleaned = sanitize_ipi_text(text)
    normalized = unicodedata.normalize("NFKD", cleaned)
    ascii_only = normalized.encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "_", ascii_only).strip("_")
    return slug or "sin_identificador"


def utc_now_str() -> str:
    """Devuelve la fecha/hora actual UTC en formato literal YYYY-MM-DD HH:MM:SS."""
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def bolivia_today() -> datetime.date:
    """Devuelve la fecha actual en hora de Bolivia (America/La_Paz, UTC-4)."""
    return datetime.datetime.now(BOLIVIA_TZ).date()


def check_waf_or_block(response: requests.Response, url: str) -> None:
    """Verifica inmediatamente bloqueos 403/429, CAPTCHA o retos WAF sin intentar evadirlos."""
    if response.status_code in (403, 429):
        _waf_abort_event.set()
        raise WAFBlockError(
            f"Bloqueo HTTP {response.status_code} detectado en {url}; abortando sin reintentos ni evasión."
        )
    ctype = (response.headers.get("Content-Type") or "").lower()
    is_text_ctype = (not ctype) or ("html" in ctype) or ("text" in ctype) or ("xhtml" in ctype)
    should_scan = is_text_ctype
    raw_text = ""
    if not should_scan:
        raw_content = getattr(response, "content", None)
        if isinstance(raw_content, (bytes, bytearray)):
            should_scan = bytes(raw_content[:64]).removeprefix(b"\xef\xbb\xbf").lstrip().startswith(b"<")
        else:
            raw_text = response.text or ""
            should_scan = raw_text.lstrip("\ufeff").lstrip().startswith("<")
    if should_scan:
        if not raw_text:
            raw_text = response.text or ""
        snippet = raw_text[:65536]
        match = _WAF_MARKER_RE.search(snippet)
        if match:
            _waf_abort_event.set()
            raise WAFBlockError(
                f"Posible reto WAF/CAPTCHA ({match.group(0)!r}) detectado en {url}; abortando."
            )


def _get_session() -> requests.Session:
    """Obtiene una sesión requests persistente por hilo (keep-alive + TLS verify=True)."""
    sess = getattr(_thread_local, "session", None)
    if sess is None:
        sess = requests.Session()
        sess.headers.update(DEFAULT_HEADERS)
        with _global_session_lock:
            _active_sessions.append(sess)
        _thread_local.session = sess
    return sess


def _close_all_sessions() -> None:
    """Cierra limpiamente todas las sesiones HTTP creadas en cualquier hilo."""
    with _global_session_lock:
        sessions = list(_active_sessions)
        _active_sessions.clear()
    for sess in sessions:
        try:
            sess.close()
        except Exception:
            pass
    if hasattr(_thread_local, "session"):
        delattr(_thread_local, "session")


def http_request(
    method: str,
    url: str,
    *,
    retries: int = 3,
    timeout: int = 30,
    delay: float = 0.25,
    extra_headers: dict[str, str] | None = None,
    data: dict[str, Any] | None = None,
    allow_404: bool = False,
) -> requests.Response | None:
    """Realiza una petición HTTP con TLS estricto, ritmo cortés, backoff exponencial y guardia WAF."""
    if _waf_abort_event.is_set():
        raise WAFBlockError("Ejecución abortada previamente por bloqueo WAF/CAPTCHA.")

    session = _get_session()
    headers = dict(extra_headers) if extra_headers else None

    for attempt in range(1, retries + 1):
        if _waf_abort_event.is_set():
            raise WAFBlockError("Ejecución abortada previamente por bloqueo WAF/CAPTCHA.")
        try:
            if delay > 0 and attempt == 1:
                time.sleep(delay)
            resp = session.request(
                method,
                url,
                headers=headers,
                data=data,
                timeout=timeout,
                verify=True,
                allow_redirects=True,
            )
            check_waf_or_block(resp, url)
            if resp.status_code == 200:
                return resp
            if allow_404 and resp.status_code == 404:
                return resp
            if resp.status_code in (500, 502, 503, 504):
                wait = min(30.0, (2 ** attempt) + random.uniform(0.1, 0.7))
                logging.warning("HTTP %d en %s (intento %d/%d), reintentando en %.1fs", resp.status_code, url, attempt, retries, wait)
                time.sleep(wait)
                continue
            logging.warning("HTTP %d inesperado en %s (intento %d/%d)", resp.status_code, url, attempt, retries)
            return resp
        except WAFBlockError:
            raise
        except requests.RequestException as exc:
            if attempt >= retries:
                logging.warning("Error de red definitivo en %s tras %d intentos: %s", url, retries, exc)
                return None
            wait = min(30.0, (2 ** attempt) + random.uniform(0.1, 0.7))
            logging.debug("Error de red en %s (intento %d/%d): %s; esperando %.1fs", url, attempt, retries, exc, wait)
            time.sleep(wait)
    return None


def fetch_html(url: str, retries: int = 3, delay_seconds: float = 0.25) -> bytes | None:
    """Descarga el contenido HTML de una URL con TLS verify=True y backoff exponencial."""
    resp = http_request("GET", url, retries=retries, delay=delay_seconds)
    if resp is not None and resp.status_code == 200:
        return resp.content
    return None


def head_metadata(url: str, *, delay: float = 0.08) -> dict[str, Any]:
    """Obtiene metadatos HTTP HEAD (status, content-length, content-type, last-modified)."""
    resp = http_request("HEAD", url, retries=2, timeout=20, delay=delay, allow_404=True)
    if resp is None:
        return {
            "http_status": None,
            "content_length_bytes": None,
            "content_type": "",
            "last_modified": "",
        }
    cl_raw = resp.headers.get("Content-Length", "").strip()
    cl_val: int | None = int(cl_raw) if cl_raw.isdigit() else None
    return {
        "http_status": int(resp.status_code),
        "content_length_bytes": cl_val,
        "content_type": sanitize_ipi_text(resp.headers.get("Content-Type", "")),
        "last_modified": sanitize_ipi_text(resp.headers.get("Last-Modified", "")),
    }


def parse_spanish_datetime(text: str) -> str | None:
    """Convierte fecha/hora en español ('7 de agosto de 2011, 11:16:00 UTC') a 'YYYY-MM-DD HH:MM:SS'."""
    cleaned = sanitize_ipi_text(text)
    m = _SPANISH_DT_RE.search(cleaned)
    if not m:
        return None
    day, month_str, year, hour, minute, second = m.groups()
    month_key = unicodedata.normalize("NFKD", month_str).encode("ascii", "ignore").decode("ascii").lower()
    month = SPANISH_MONTHS.get(month_key)
    if not month:
        return None
    try:
        dt = datetime.datetime(int(year), month, int(day), int(hour), int(minute), int(second))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def parse_spanish_date(text: str) -> str | None:
    """Convierte fecha en español ('20 de noviembre de 2016') a 'YYYY-MM-DD'."""
    cleaned = sanitize_ipi_text(text)
    m = _SPANISH_DATE_RE.search(cleaned)
    if not m:
        return None
    day, month_str, year = m.groups()
    month_key = unicodedata.normalize("NFKD", month_str).encode("ascii", "ignore").decode("ascii").lower()
    month = SPANISH_MONTHS.get(month_key)
    if not month:
        return None
    try:
        d = datetime.date(int(year), month, int(day))
        return d.strftime("%Y-%m-%d")
    except ValueError:
        return None


def parse_numeric_with_qualifier(
    raw: Any,
    *,
    min_val: float | None = None,
    max_val: float | None = None,
    strip_units: tuple[str, ...] = (),
) -> tuple[float | None, str]:
    """Parsea un número (con coma decimal opcional) y devuelve calificadores no numéricos residuales."""
    text = sanitize_ipi_text(raw)
    if not text:
        return None, ""
    norm = text.replace(",", ".")
    m = _NUM_RE.search(norm)
    if not m:
        return None, text
    val = float(m.group(0))
    if (min_val is not None and val < min_val) or (max_val is not None and val > max_val):
        return None, text

    # Determinar si existe texto calificador más allá de la unidad estándar (ej. 'km', 'M')
    residual = (norm[: m.start()] + norm[m.end() :]).strip()
    residual_norm = re.sub(r"[.\s]+", " ", residual).strip().lower()
    allowed_units = {u.lower().rstrip(".") for u in strip_units}
    if residual_norm and residual_norm not in allowed_units:
        return val, text
    return val, ""


def _decimal_places(raw: Any) -> int:
    s = str(raw).strip().replace(",", ".")
    if "." not in s:
        return 0
    return len(s.split(".", 1)[1].rstrip("0")) if s.split(".", 1)[1] else 0


def parse_event_detail_html(
    html_bytes: bytes,
    event_id: int,
    *,
    is_preliminar: bool = False,
    manifest_row: dict[str, Any] | None = None,
    historical_ids: set[int] | None = None,
) -> dict[str, Any] | None:
    """Parsea el HTML de `/detalle-sismo/?ID=<N>` o `/detalle-auto/?ID=<N>`."""
    text_probe = html_bytes.decode("utf-8", errors="replace")
    soup = BeautifulSoup(html_bytes, "html.parser")
    container = soup.select_one(".osc-detalle-container")
    if not container:
        return None

    mag_el = container.select_one(".osc-detalle-header-mag")
    raw_mag_html = sanitize_ipi_text(mag_el.get_text(" ", strip=True)) if mag_el else ""
    raw_mag_manifest = sanitize_ipi_text(manifest_row.get("Magnitud", "")) if manifest_row else ""
    # Preferir el valor del manifiesto cuando contiene calificador más rico (ej. '(Neic)' o 'Ml')
    raw_mag_choice = raw_mag_manifest if len(raw_mag_manifest) > len(re.sub(r"^M\s+", "", raw_mag_html)) else raw_mag_html
    magnitud, mag_qual = parse_numeric_with_qualifier(
        raw_mag_choice, min_val=0.0, max_val=10.0, strip_units=("m", "ml", "mw", "mb", "ms")
    )
    # Si venía 'Ml 4.4' o '7.5 (Neic)', conservar el texto original exacto
    if raw_mag_manifest and not re.fullmatch(r"\d+(?:[.,]\d+)?", raw_mag_manifest):
        mag_qual = raw_mag_manifest

    region_el = container.select_one(".osc-detalle-header-info h2")
    region_base = sanitize_ipi_text(region_el.get_text(" ", strip=True)) if region_el else ""
    if not region_base and manifest_row:
        region_base = sanitize_ipi_text(manifest_row.get("Region", ""))

    fields: dict[str, Any] = {}
    for row in container.select(".osc-dato-fila"):
        label_el = row.select_one(".osc-dato-label")
        val_el = row.select_one(".osc-dato-valor")
        if not label_el or not val_el:
            continue
        label = sanitize_ipi_text(label_el.get_text(" ", strip=True)).lower()
        fields[label] = val_el

    # Referencia epicentral (unir líneas separadas por <br> con ' | ')
    distancia_epicentral = ""
    if "referencia epicentral" in fields:
        val_el = fields["referencia epicentral"]
        raw_lines = val_el.get_text("\n", strip=True).split("\n")
        clean_lines = [sanitize_ipi_text(ln) for ln in raw_lines if sanitize_ipi_text(ln)]
        distancia_epicentral = " | ".join(clean_lines)

    # Fecha y hora local + UTC (maneja día UTC sin cero inicial)
    fecha_local = ""
    fecha_utc = ""
    if "fecha y hora" in fields:
        val_el = fields["fecha y hora"]
        span_utc = val_el.find("span")
        if span_utc:
            fecha_utc = parse_spanish_datetime(span_utc.get_text(" ", strip=True)) or ""
        full_lines = [sanitize_ipi_text(ln) for ln in val_el.get_text("\n", strip=True).split("\n") if sanitize_ipi_text(ln)]
        for ln in full_lines:
            if "utc" in ln.lower() and not fecha_utc:
                fecha_utc = parse_spanish_datetime(ln) or ""
            elif "hrs" in ln.lower() and not fecha_local:
                fecha_local = parse_spanish_datetime(ln) or ""
        if not fecha_local and full_lines:
            fecha_local = parse_spanish_datetime(full_lines[0]) or ""

    if not fecha_local and manifest_row:
        mf = sanitize_ipi_text(manifest_row.get("Fecha", ""))
        mh = sanitize_ipi_text(manifest_row.get("Hora", ""))
        if mf and mh:
            if re.fullmatch(r"\d{1,2}:\d{2}", mh):
                mh = f"{mh}:00"
            fecha_local = f"{mf} {mh}"

    if fecha_local and not fecha_utc:
        try:
            dt_loc = datetime.datetime.strptime(fecha_local, "%Y-%m-%d %H:%M:%S").replace(tzinfo=BOLIVIA_TZ)
            fecha_local = dt_loc.strftime("%Y-%m-%d %H:%M:%S")
            fecha_utc = dt_loc.astimezone(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            logging.warning("Fecha local inválida para ID=%s: %r", event_id, fecha_local)
            fecha_local = ""
    elif fecha_utc and not fecha_local:
        try:
            dt_u = datetime.datetime.strptime(fecha_utc, "%Y-%m-%d %H:%M:%S").replace(tzinfo=datetime.timezone.utc)
            fecha_utc = dt_u.strftime("%Y-%m-%d %H:%M:%S")
            fecha_local = dt_u.astimezone(BOLIVIA_TZ).strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            logging.warning("Fecha UTC inválida para ID=%s: %r", event_id, fecha_utc)
            fecha_utc = ""

    # Coordenadas preservando máxima precisión disponible entre HTML, JS y manifiesto AJAX
    latitud: float | None = None
    longitud: float | None = None
    lat_str = ""
    lon_str = ""
    for key, val_el in fields.items():
        if "latitud" in key and "longitud" in key:
            coord_text = sanitize_ipi_text(val_el.get_text(" ", strip=True))
            nums = _NUM_RE.findall(coord_text.replace(",", " "))
            if len(nums) >= 2:
                lat_str, lon_str = nums[0], nums[1]
            break
    if not lat_str or not lon_str:
        m_lat = _JS_LAT_RE.search(text_probe)
        m_lng = _JS_LNG_RE.search(text_probe)
        if m_lat and m_lng:
            lat_str, lon_str = m_lat.group(1), m_lng.group(1)

    if manifest_row:
        m_lat_val = manifest_row.get("Latitud")
        m_lon_val = manifest_row.get("Longitud")
        if m_lat_val is not None and m_lon_val is not None:
            m_lat_s = str(m_lat_val).strip()
            m_lon_s = str(m_lon_val).strip()
            if re.fullmatch(r"[-+]?\d+(?:[.,]\d+)?", m_lat_s) and re.fullmatch(r"[-+]?\d+(?:[.,]\d+)?", m_lon_s):
                cand_lat = float(m_lat_s.replace(",", "."))
                cand_lon = float(m_lon_s.replace(",", "."))
                if -90.0 <= cand_lat <= 90.0 and -180.0 <= cand_lon <= 180.0:
                    if not lat_str or _decimal_places(m_lat_s) > _decimal_places(lat_str):
                        lat_str = m_lat_s
                    if not lon_str or _decimal_places(m_lon_s) > _decimal_places(lon_str):
                        lon_str = m_lon_s
                else:
                    logging.warning(
                        "Coordenadas de manifiesto fuera de rango para ID=%s: (%s, %s)",
                        event_id,
                        m_lat_s,
                        m_lon_s,
                    )

    if lat_str and lon_str:
        try:
            cand_lat = float(lat_str.replace(",", "."))
            cand_lon = float(lon_str.replace(",", "."))
            if -90.0 <= cand_lat <= 90.0 and -180.0 <= cand_lon <= 180.0:
                latitud = cand_lat
                longitud = cand_lon
            else:
                logging.warning("Coordenadas fuera de rango para ID=%s: (%s, %s)", event_id, lat_str, lon_str)
        except ValueError:
            logging.warning("Coordenadas no numéricas para ID=%s: (%r, %r)", event_id, lat_str, lon_str)

    # Profundidad (conservar calificadores en observaciones si es cualitativa o mixta)
    prof_raw_html = ""
    for key, val_el in fields.items():
        if "profundidad" in key:
            prof_raw_html = sanitize_ipi_text(val_el.get_text(" ", strip=True))
            break
    prof_raw_manifest = sanitize_ipi_text(manifest_row.get("Profundidad", "")) if manifest_row else ""
    prof_choice = prof_raw_html or prof_raw_manifest
    profundidad, prof_qual = parse_numeric_with_qualifier(
        prof_choice, min_val=0.0, max_val=800.0, strip_units=("km", "km.")
    )
    if prof_raw_manifest and not prof_qual:
        _, m_prof_qual = parse_numeric_with_qualifier(
            prof_raw_manifest, min_val=0.0, max_val=800.0, strip_units=("km", "km.")
        )
        if m_prof_qual:
            prof_qual = m_prof_qual

    # Intensidad (MM)
    intensidad_mm = ""
    for key, val_el in fields.items():
        if "intensidad" in key:
            intensidad_mm = sanitize_ipi_text(val_el.get_text(" ", strip=True))
            break

    # Observaciones
    observaciones = ""
    if "observaciones" in fields:
        observaciones = sanitize_ipi_text(fields["observaciones"].get_text(" ", strip=True))
    extra_notes: list[str] = []
    if mag_qual:
        extra_notes.append(f"Magnitud original: {mag_qual}")
    if prof_qual:
        extra_notes.append(f"Profundidad: {prof_qual}")
    if extra_notes:
        suffix = " | ".join(extra_notes)
        observaciones = f"{observaciones} | {suffix}" if observaciones else suffix

    capturado_en = utc_now_str()

    if is_preliminar:
        badge_el = container.select_one(".osc-etiqueta-preliminar-detalle")
        estado_etiqueta = sanitize_ipi_text(badge_el.get_text(" ", strip=True)).upper() if badge_el else "PRELIMINAR"
        if estado_etiqueta != "PRELIMINAR":
            estado_etiqueta = "PRELIMINAR"
        return {
            "id_preliminar": int(event_id),
            "enlace_detalle": f"{DETALLE_AUTO_URL}?ID={event_id}",
            "magnitud": magnitud,
            "region_base": region_base,
            "profundidad": profundidad,
            "intensidad_mm": intensidad_mm,
            "distancia_epicentral": distancia_epicentral,
            "observaciones": observaciones,
            "latitud": latitud,
            "longitud": longitud,
            "fecha_hora_registro": fecha_local,
            "fecha_hora_utc": fecha_utc,
            "estado_etiqueta": estado_etiqueta,
            "fuente": "observatorio_san_calixto_auto_bul",
            "capturado_en": capturado_en,
        }

    # Sidebar de informe sísmico asociado (si existe)
    informe_sismico_id: int | None = None
    sidebar = soup.select_one(".osc-informe-sidebar")
    if sidebar:
        link_el = sidebar.select_one("a[href*='id=']")
        if link_el and link_el.get("href"):
            qs = parse_qs(urlparse(html_lib.unescape(link_el["href"])).query)
            id_vals = qs.get("id") or qs.get("ID")
            if id_vals and id_vals[0].isdigit():
                informe_sismico_id = int(id_vals[0])

    enlace_legado = ""
    if historical_ids and event_id in historical_ids:
        enlace_legado = LEGACY_DETAIL_TEMPLATE.format(id_evento=event_id)

    return {
        "id_evento": int(event_id),
        "enlace_detalle": f"{DETALLE_SISMO_URL}?ID={event_id}",
        "enlace_detalle_legado": enlace_legado,
        "magnitud": magnitud,
        "region_base": region_base,
        "profundidad": profundidad,
        "intensidad_mm": intensidad_mm,
        "distancia_epicentral": distancia_epicentral,
        "observaciones": observaciones,
        "informe_sismico_id": informe_sismico_id,
        "latitud": latitud,
        "longitud": longitud,
        "fecha_hora_registro": fecha_local,
        "fecha_hora_utc": fecha_utc,
        "fuente": "observatorio_san_calixto",
        "capturado_en": capturado_en,
    }


def fetch_osc_mapa_manifest() -> dict[int, dict[str, Any]]:
    """Obtiene el manifiesto completo de IDs validados vía `POST /wp-admin/admin-ajax.php` (`osc_mapa_datos`)."""
    logging.info("Obteniendo nonce vivo desde %s ...", SISMICIDAD_URL)
    page_resp = http_request("GET", SISMICIDAD_URL, retries=3, delay=0.2)
    if page_resp is None or page_resp.status_code != 200:
        raise RuntimeError("No se pudo descargar /sismicidad/ para extraer osc_ajax.nonce")

    m = _NONCE_RE.search(page_resp.text)
    if not m:
        raise RuntimeError("No se encontró osc_ajax.nonce en el HTML de /sismicidad/")
    nonce = m.group(1)

    payload = {
        "action": "osc_mapa_datos",
        "nonce": nonce,
        "fecha_inicio": "2000-01-01",
        "fecha_fin": f"{bolivia_today().year + 1}-12-31",
        "mag_min": "0",
        "mag_max": "10",
        "prof_min": "0",
        "prof_max": "1000",
    }
    resp = http_request(
        "POST",
        AJAX_URL,
        retries=3,
        timeout=60,
        delay=0.3,
        extra_headers={"Referer": SISMICIDAD_URL},
        data=payload,
    )
    if resp is None or resp.status_code != 200:
        raise RuntimeError("Fallo al consultar osc_mapa_datos en admin-ajax.php")

    body = resp.json()
    if not body.get("success") or "eventos" not in body.get("data", {}):
        raise RuntimeError(f"Respuesta inesperada de osc_mapa_datos: {str(body)[:300]}")

    events = body["data"]["eventos"]
    manifest: dict[int, dict[str, Any]] = {}
    for ev in events:
        try:
            ev_id = int(ev["ID"])
        except (KeyError, TypeError, ValueError):
            continue
        manifest[ev_id] = ev

    logging.info("Manifiesto osc_mapa_datos obtenido: %d eventos vivos (ID %d..%d)", len(manifest), min(manifest), max(manifest))
    return manifest


def _load_historical_ids(data_dir: Path) -> set[int]:
    """Carga el conjunto de `id_evento` del archivo histórico congelado (solo lectura)."""
    hist_csv = data_dir / "sismology_historica.csv"
    if not hist_csv.is_file():
        return set()
    ids: set[int] = set()
    with open(hist_csv, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            val = row.get("id_evento", "").strip()
            if val.isdigit():
                ids.add(int(val))
    return ids


def _read_csv_rows(csv_path: Path) -> list[dict[str, str]]:
    if not csv_path.is_file():
        return []
    with open(csv_path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _write_csv_and_parquet(
    rows: list[dict[str, Any]],
    columns: list[str],
    output_dir: Path,
    base_name: str,
    output_formats: list[str],
    *,
    int_cols: tuple[str, ...] = (),
    float_cols: tuple[str, ...] = (),
) -> list[Path]:
    """Escribe CSV UTF-8 sin BOM con saltos LF (`\\n`) y espejo Parquet tipado."""
    saved: list[Path] = []
    output_dir.mkdir(parents=True, exist_ok=True)
    fmts = [f.strip().lower() for f in output_formats if f.strip()]

    null_tokens = {"", "nan", "none", "null", "nat", "<na>"}
    # Normalizar cadenas para CSV y detectar posibles residuos IPI
    normalized_rows: list[dict[str, Any]] = []
    for row in rows:
        out: dict[str, Any] = {}
        for col in columns:
            val = row.get(col)
            if val is None or (not isinstance(val, (list, dict, tuple, set)) and pd.isna(val)):
                out[col] = ""
            elif col in int_cols:
                s = str(val).strip()
                out[col] = int(float(s)) if s.lower() not in null_tokens else ""
            elif col in float_cols:
                s = str(val).strip()
                if s.lower() in null_tokens:
                    out[col] = ""
                else:
                    # Preservar literal numérico sin notación científica ni redondeo espurio
                    out[col] = s
            else:
                out[col] = sanitize_ipi_text(val)
        normalized_rows.append(out)

    if "csv" in fmts:
        csv_path = output_dir / f"{base_name}.csv"
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
            writer.writeheader()
            writer.writerows(normalized_rows)
        logging.info("Guardado CSV: %s (%d filas)", csv_path, len(normalized_rows))
        saved.append(csv_path)

    if "parquet" in fmts:
        pq_path = output_dir / f"{base_name}.parquet"
        df = pd.DataFrame(normalized_rows, columns=columns)
        for col in int_cols:
            if col in df.columns:
                num = pd.to_numeric(df[col].replace("", None), errors="coerce")
                df[col] = num.astype("Int64")
        for col in float_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col].replace("", None), errors="coerce").astype("float64")
        for col in columns:
            if col not in int_cols and col not in float_cols:
                df[col] = df[col].replace("", None)
        df.to_parquet(pq_path, index=False)
        logging.info("Guardado Parquet: %s (%d filas)", pq_path, len(df))
        saved.append(pq_path)

    return saved


def _preserve_exact_coord_str(val: Any) -> str:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    return str(val).strip()


def _validate_base_name(base_name: str) -> str:
    """Valida que --base-name sea un identificador simple y no apunte a un dataset congelado."""
    if not isinstance(base_name, str) or any(ord(ch) < 32 or ord(ch) == 127 for ch in base_name):
        raise ValueError(f"El nombre base {base_name!r} contiene caracteres de control no permitidos.")
    clean = base_name.strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", clean):
        raise ValueError(
            f"El nombre base '{base_name}' no es válido: solo se permiten caracteres [A-Za-z0-9_-] "
            "(sin rutas, separadores, extensiones ni espacios internos)."
        )
    if clean.lower() in FROZEN_DATASETS:
        raise ValueError(
            f"El nombre base '{clean}' corresponde a un dataset congelado y nunca debe ser modificado por el extractor."
        )
    return clean


def extract_sismology(
    *,
    mode: str,
    data_dir: Path,
    base_name: str,
    output_formats: list[str],
    workers: int,
    max_pages: int,
    checkpoint_dir: Path | None,
    request_delay: float = 0.08,
) -> pd.DataFrame:
    """Extrae el catálogo validado activo desde `osc_mapa_datos` + `/detalle-sismo/?ID=<N>`."""
    base_name = _validate_base_name(base_name)
    manifest = fetch_osc_mapa_manifest()
    historical_ids = _load_historical_ids(data_dir)
    csv_path = data_dir / f"{base_name}.csv"

    existing_by_id: dict[int, dict[str, Any]] = {}
    if mode == "incremental" and csv_path.is_file():
        for row in _read_csv_rows(csv_path):
            raw_id = row.get("id_evento", "").strip()
            if raw_id.isdigit():
                existing_by_id[int(raw_id)] = row
        logging.info("sismology incremental: %d registros existentes cargados.", len(existing_by_id))

    cutoff_date = (bolivia_today() - datetime.timedelta(days=30)).strftime("%Y-%m-%d")
    target_ids: list[int] = []
    for ev_id in sorted(manifest.keys(), reverse=True):
        if mode == "incremental" and existing_by_id:
            if ev_id not in existing_by_id:
                target_ids.append(ev_id)
            else:
                m_fecha = str(manifest[ev_id].get("Fecha", "")).strip()
                ex_fecha = str(existing_by_id[ev_id].get("fecha_hora_registro", ""))[:10]
                if m_fecha >= cutoff_date or ex_fecha >= cutoff_date:
                    target_ids.append(ev_id)
        else:
            target_ids.append(ev_id)

    if max_pages > 0:
        cap = max_pages * 20
        target_ids = target_ids[:cap]
        logging.info("Límite --max-pages=%d aplicado: %d IDs objetivo.", max_pages, len(target_ids))

    # Checkpoint JSONL opcional para reanudación en backfill completo
    cp_records: dict[int, dict[str, Any]] = {}
    cp_file: Path | None = None
    cp_lock = threading.Lock()
    if checkpoint_dir is not None:
        checkpoint_dir.mkdir(parents=True, exist_ok=True)
        cp_file = checkpoint_dir / "detalle_sismo.jsonl"
        if cp_file.is_file() and mode != "incremental":
            with open(cp_file, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                        if isinstance(rec.get("id_evento"), int):
                            cp_records[rec["id_evento"]] = rec
                    except json.JSONDecodeError:
                        continue
            logging.info("Checkpoint reanudado: %d registros previos en %s", len(cp_records), cp_file)

    to_fetch = [ev_id for ev_id in target_ids if ev_id not in cp_records]
    logging.info("sismology: %d IDs objetivo, %d por descargar (workers=%d, delay=%.2fs)", len(target_ids), len(to_fetch), workers, request_delay)

    def fetch_one(ev_id: int) -> tuple[int, dict[str, Any] | None]:
        url = f"{DETALLE_SISMO_URL}?ID={ev_id}"
        html_bytes = fetch_html(url, retries=4, delay_seconds=request_delay)
        if not html_bytes:
            return ev_id, None
        parsed = parse_event_detail_html(
            html_bytes,
            ev_id,
            is_preliminar=False,
            manifest_row=manifest.get(ev_id),
            historical_ids=historical_ids,
        )
        if parsed is None:
            return ev_id, None
        # Asegurar strings exactos de lat/lon desde parseo o manifiesto
        parsed["latitud"] = _preserve_exact_coord_str(parsed["latitud"])
        parsed["longitud"] = _preserve_exact_coord_str(parsed["longitud"])
        if cp_file is not None:
            with cp_lock:
                with open(cp_file, "a", encoding="utf-8", newline="\n") as f:
                    f.write(json.dumps(parsed, ensure_ascii=False) + "\n")
        return ev_id, parsed

    fetched: dict[int, dict[str, Any]] = dict(cp_records)
    failed_ids: list[int] = []

    if to_fetch:
        with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:
            futures = {executor.submit(fetch_one, ev_id): ev_id for ev_id in to_fetch}
            with tqdm(total=len(to_fetch), desc="Extrayendo detalle-sismo") as pbar:
                for future in as_completed(futures):
                    ev_id = futures[future]
                    try:
                        _, rec = future.result()
                        if rec is not None:
                            fetched[ev_id] = rec
                        else:
                            failed_ids.append(ev_id)
                    except WAFBlockError:
                        executor.shutdown(wait=False, cancel_futures=True)
                        raise
                    except Exception as exc:
                        logging.warning("Error en ID=%d: %s", ev_id, exc)
                        failed_ids.append(ev_id)
                    pbar.update(1)

    # Reintento secuencial final para IDs fallidos
    if failed_ids:
        logging.warning("Reintentando secuencialmente %d IDs fallidos...", len(failed_ids))
        still_failed: list[int] = []
        for ev_id in sorted(failed_ids):
            _, rec = fetch_one(ev_id)
            if rec is not None:
                fetched[ev_id] = rec
            else:
                still_failed.append(ev_id)
        if still_failed:
            logging.error("IDs que fallaron definitivamente (%d): %s", len(still_failed), still_failed[:20])
            if mode != "incremental":
                raise RuntimeError(f"Fallo definitivo descargando {len(still_failed)} eventos en modo {mode}")

    # Fusionar: mantener registros previos en modo incremental (solo de IDs que siguen vivos o existentes)
    merged: dict[int, dict[str, Any]] = {}
    if mode == "incremental" and existing_by_id:
        for ev_id, row in existing_by_id.items():
            merged[ev_id] = row
    for ev_id, rec in fetched.items():
        merged[ev_id] = rec

    rows_sorted = sorted(
        merged.values(),
        key=lambda r: (str(r.get("fecha_hora_utc", "")), int(r.get("id_evento", 0))),
        reverse=True,
    )

    if rows_sorted:
        _write_csv_and_parquet(
            rows_sorted,
            TARGET_COLUMNS,
            data_dir,
            base_name,
            output_formats,
            int_cols=("id_evento", "informe_sismico_id"),
            float_cols=("magnitud", "profundidad", "latitud", "longitud"),
        )
    return pd.DataFrame(rows_sorted, columns=TARGET_COLUMNS)


def extract_sismology_preliminar(
    *,
    mode: str,
    data_dir: Path,
    output_formats: list[str],
    request_delay: float = 0.2,
    max_consecutive_missing: int = 20,
) -> pd.DataFrame:
    """Extrae de forma acumulada (append-only) las detecciones automáticas `/detalle-auto/?ID=<N>`."""
    csv_path = data_dir / "sismology_preliminar.csv"
    existing_by_id: dict[int, dict[str, Any]] = {}
    if csv_path.is_file():
        for row in _read_csv_rows(csv_path):
            raw_id = row.get("id_preliminar", "").strip()
            if raw_id.isdigit():
                existing_by_id[int(raw_id)] = row

    max_existing = max(existing_by_id.keys()) if existing_by_id else 0
    if mode == "incremental" and max_existing > 0:
        start_id = max(1, max_existing - 5)
    else:
        start_id = 1

    logging.info("sismology_preliminar: escaneando desde ID=%d (existentes=%d, max=%d)", start_id, len(existing_by_id), max_existing)

    merged: dict[int, dict[str, Any]] = dict(existing_by_id)
    cur_id = start_id
    consecutive_missing = 0
    fetched_new = 0

    while True:
        url = f"{DETALLE_AUTO_URL}?ID={cur_id}"
        html_bytes = fetch_html(url, retries=3, delay_seconds=request_delay)
        if html_bytes is None:
            logging.warning("Fallo HTTP en detalle-auto ID=%d", cur_id)
            consecutive_missing += 1
        else:
            parsed = parse_event_detail_html(html_bytes, cur_id, is_preliminar=True)
            if parsed is not None:
                parsed["latitud"] = _preserve_exact_coord_str(parsed["latitud"])
                parsed["longitud"] = _preserve_exact_coord_str(parsed["longitud"])
                # En append-only, actualizar solo si es nuevo o dentro de la ventana reciente
                if cur_id not in merged or cur_id >= max(1, max_existing - 5):
                    merged[cur_id] = parsed
                    fetched_new += 1
                consecutive_missing = 0
            else:
                consecutive_missing += 1

        if cur_id > max_existing and consecutive_missing >= max_consecutive_missing:
            break
        cur_id += 1

    rows_sorted = sorted(
        merged.values(),
        key=lambda r: (str(r.get("fecha_hora_utc", "")), int(r.get("id_preliminar", 0))),
        reverse=True,
    )
    logging.info("sismology_preliminar: %d registros totales acumulados (%d actualizados/nuevos)", len(rows_sorted), fetched_new)

    if rows_sorted:
        _write_csv_and_parquet(
            rows_sorted,
            PRELIM_COLUMNS,
            data_dir,
            "sismology_preliminar",
            output_formats,
            int_cols=("id_preliminar",),
            float_cols=("magnitud", "profundidad", "latitud", "longitud"),
        )
    return pd.DataFrame(rows_sorted, columns=PRELIM_COLUMNS)


def _fetch_station_page_info(code: str, *, delay: float = 0.25) -> tuple[dict[str, Any], list[str]]:
    """Descarga `/helis/?est=<CODE>` y extrae metadatos de estación + fechas disponibles en el sidebar."""
    url = f"{HELIS_URL}?est={code}"
    html_bytes = fetch_html(url, retries=3, delay_seconds=delay)
    if not html_bytes:
        raise RuntimeError(f"No se pudo obtener /helis/?est={code}")

    text = html_bytes.decode("utf-8", errors="replace")
    soup = BeautifulSoup(html_bytes, "html.parser")

    # Prefijo FDSN real desde la imagen GIF del helicorder
    prefijo_fdsn = ""
    img_el = soup.select_one(".osc-heli-img-container img[src*='.gif']")
    if img_el and img_el.get("src"):
        m = _HELI_PREFIX_RE.search(img_el["src"])
        if m:
            prefijo_fdsn = m.group(1)

    # Metadatos de texto en .osc-info-texto (normalizando variantes de etiqueta)
    region = tipo_sensor = canales = transmision = caracteristicas = ""
    info_el = soup.select_one(".osc-info-texto")
    if info_el:
        for b_tag in info_el.find_all("b"):
            label = sanitize_ipi_text(b_tag.get_text(" ", strip=True)).rstrip(":").lower()
            parts: list[str] = []
            sib = b_tag.next_sibling
            while sib is not None and getattr(sib, "name", None) not in ("br", "b"):
                if isinstance(sib, str):
                    parts.append(sib)
                else:
                    parts.append(sib.get_text(" ", strip=True))
                sib = sib.next_sibling
            val = sanitize_ipi_text(" ".join(parts))
            if label.startswith("regi"):
                region = val
            elif "tipo de sensor" in label:
                tipo_sensor = val
            elif label.startswith("canal"):
                canales = val
            elif label.startswith("transmisi"):
                transmision = val
            elif label.startswith("caracter"):
                caracteristicas = val

    # Coordenadas desde script inline
    m_lat = _JS_LAT_RE.search(text)
    m_lng = _JS_LNG_RE.search(text)
    lat_str = m_lat.group(1) if m_lat else ""
    lng_str = m_lng.group(1) if m_lng else ""

    # Fotografía de estación
    url_foto = ""
    photo_el = soup.select_one("img[src*='assets/estaciones/']")
    if photo_el and photo_el.get("src"):
        url_foto = urljoin(BASE_URL, photo_el["src"].strip())

    # Fechas disponibles en el sidebar (ventana móvil de 8 días)
    dates_found: set[str] = set()
    for a_tag in soup.select("a[href*='fec=']"):
        qs = parse_qs(urlparse(html_lib.unescape(a_tag.get("href", ""))).query)
        for fec in qs.get("fec", []):
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", fec):
                dates_found.add(fec)

    station = {
        "codigo_estacion": code,
        "prefijo_fdsn": prefijo_fdsn,
        "region": region,
        "tipo_sensor": tipo_sensor,
        "canales": canales,
        "transmision": transmision,
        "caracteristicas": caracteristicas,
        "latitud": lat_str,
        "longitud": lng_str,
        "url_foto": url_foto,
        "url_pagina": url,
        "fuente": "observatorio_san_calixto",
        "capturado_en": utc_now_str(),
    }
    return station, sorted(dates_found, reverse=True)


def _discover_station_codes(delay: float = 0.25) -> list[str]:
    html_bytes = fetch_html(HELIS_URL, retries=3, delay_seconds=delay)
    if not html_bytes:
        raise RuntimeError("No se pudo obtener el listado de estaciones desde /helis/")
    soup = BeautifulSoup(html_bytes, "html.parser")
    codes: set[str] = set()
    for a_tag in soup.select("a[href*='est=']"):
        qs = parse_qs(urlparse(html_lib.unescape(a_tag.get("href", ""))).query)
        for est in qs.get("est", []):
            code = est.strip().upper()
            if re.fullmatch(r"[A-Z0-9]{3,6}", code):
                codes.add(code)
    return sorted(codes)


def extract_estaciones_and_helicorders(
    *,
    want_estaciones: bool,
    want_helicorders: bool,
    mode: str,
    data_dir: Path,
    output_formats: list[str],
    request_delay: float = 0.25,
) -> tuple[pd.DataFrame | None, pd.DataFrame | None]:
    """Extrae el catálogo de estaciones (`/helis/`) y/o el registro diario append-only de helicorders."""
    codes = _discover_station_codes(delay=request_delay)
    logging.info("Estaciones descubiertas en /helis/: %d (%s)", len(codes), ", ".join(codes))

    stations: list[dict[str, Any]] = []
    station_dates: dict[str, list[str]] = {}
    for code in tqdm(codes, desc="Consultando estaciones /helis/"):
        st, dates = _fetch_station_page_info(code, delay=request_delay)
        if not st["prefijo_fdsn"]:
            logging.warning("Estación %s sin prefijo FDSN detectado en GIF!", code)
        stations.append(st)
        station_dates[code] = dates

    est_df: pd.DataFrame | None = None
    if want_estaciones:
        stations_sorted = sorted(stations, key=lambda r: r["codigo_estacion"])
        _write_csv_and_parquet(
            stations_sorted,
            ESTACIONES_COLUMNS,
            data_dir,
            "estaciones_sismicas",
            output_formats,
            float_cols=("latitud", "longitud"),
        )
        est_df = pd.DataFrame(stations_sorted, columns=ESTACIONES_COLUMNS)

    heli_df: pd.DataFrame | None = None
    if want_helicorders:
        csv_path = data_dir / "registros_helicorders.csv"
        existing_by_id: dict[str, dict[str, Any]] = {}
        if csv_path.is_file():
            for row in _read_csv_rows(csv_path):
                rid = row.get("registro_id", "").strip()
                if rid:
                    existing_by_id[rid] = row

        # Refrescar todas las fechas visibles en el sidebar (D-0..D-7/D-8) para capturar actualizaciones tardías (p. ej. D+2).
        refresh_dates = {fec for dates in station_dates.values() for fec in dates}

        merged: dict[str, dict[str, Any]] = dict(existing_by_id)
        head_targets: list[tuple[dict[str, Any], str]] = []
        for st in stations:
            code = st["codigo_estacion"]
            prefix = st["prefijo_fdsn"]
            if not prefix:
                continue
            for fec in station_dates.get(code, []):
                rid = f"{code}_{fec}"
                if mode == "incremental" and rid in existing_by_id and fec not in refresh_dates:
                    if str(existing_by_id[rid].get("http_status", "")).strip() == "200":
                        continue
                head_targets.append((st, fec))

        logging.info("registros_helicorders: %d comprobaciones HTTP HEAD por realizar (existentes=%d)", len(head_targets), len(existing_by_id))
        for st, fec in tqdm(head_targets, desc="HEAD helicorders GIF"):
            code = st["codigo_estacion"]
            prefix = st["prefijo_fdsn"]
            ymd = fec.replace("-", "")
            url_gif = f"{BASE_URL}/wp-content/uploads/helicorders/{prefix}.{ymd}00.gif"
            meta = head_metadata(url_gif, delay=request_delay)
            rid = f"{code}_{fec}"
            existing_row = existing_by_id.get(rid)
            if meta["http_status"] is None and existing_row and str(existing_row.get("http_status", "")).strip() == "200":
                logging.warning(
                    "Fallo transitorio HTTP HEAD para %s; preservando fila previa con HTTP 200.",
                    rid,
                )
                continue
            merged[rid] = {
                "registro_id": rid,
                "codigo_estacion": code,
                "fecha_sismograma": fec,
                "prefijo_fdsn": prefix,
                "url_gif": url_gif,
                "http_status": meta["http_status"],
                "content_length_bytes": meta["content_length_bytes"],
                "content_type": meta["content_type"],
                "last_modified": meta["last_modified"],
                "capturado_en": utc_now_str(),
            }

        rows_sorted = sorted(
            merged.values(),
            key=lambda r: (str(r.get("fecha_sismograma", "")), str(r.get("codigo_estacion", ""))),
            reverse=True,
        )
        _write_csv_and_parquet(
            rows_sorted,
            HELICORDER_COLUMNS,
            data_dir,
            "registros_helicorders",
            output_formats,
            int_cols=("http_status", "content_length_bytes"),
        )
        heli_df = pd.DataFrame(rows_sorted, columns=HELICORDER_COLUMNS)

    return est_df, heli_df


def extract_publicaciones_osc(
    *,
    mode: str,
    full_years: bool,
    data_dir: Path,
    output_formats: list[str],
    request_delay: float = 0.2,
) -> pd.DataFrame:
    """Extrae las 5 familias documentales sísmicas del OSC (excluye politicas_prevencion.pdf)."""
    current_year = bolivia_today().year
    current_month = bolivia_today().month
    csv_path = data_dir / "publicaciones_osc.csv"

    prior_by_id: dict[str, dict[str, Any]] = {}
    if csv_path.is_file():
        for row in _read_csv_rows(csv_path):
            pid = row.get("id_publicacion", "").strip()
            if pid:
                prior_by_id[pid] = row

    existing_by_id: dict[str, dict[str, Any]] = (
        dict(prior_by_id) if (mode == "incremental" and not full_years) else {}
    )
    if existing_by_id:
        logging.info("publicaciones_osc incremental: %d registros existentes cargados.", len(existing_by_id))

    if mode == "incremental" and not full_years and existing_by_id:
        years_informes = [current_year - 1, current_year] if current_month <= 2 else [current_year]
        years_anuales = [current_year - 1, current_year]
        years_mensuales = [current_year - 1, current_year] if current_month <= 2 else [current_year]
    else:
        years_informes = list(range(2016, current_year + 1))
        years_anuales = list(range(2016, current_year + 1))
        years_mensuales = list(range(2016, current_year + 1))

    collected: dict[str, dict[str, Any]] = dict(existing_by_id)
    now_str = utc_now_str()

    # 1. Informes Sísmicos
    for year in years_informes:
        idx_url = f"{DOCUMENTACION_URL}?vista=buscador&anio={year}"
        html_bytes = fetch_html(idx_url, delay_seconds=request_delay)
        if not html_bytes:
            continue
        soup = BeautifulSoup(html_bytes, "html.parser")
        for a_item in soup.select(".osc-inf-lista a.osc-inf-item"):
            href = urljoin(BASE_URL, html_lib.unescape(a_item.get("href", "")))
            qs = parse_qs(urlparse(href).query)
            id_vals = qs.get("id", [])
            if not id_vals or not id_vals[0].isdigit():
                continue
            ev_id = int(id_vals[0])
            pid = f"informe_{ev_id}"
            strong_el = a_item.select_one("strong")
            titulo = sanitize_ipi_text(strong_el.get_text(" ", strip=True)) if strong_el else f"Informe {ev_id}"
            spans = [sanitize_ipi_text(s.get_text(" ", strip=True)) for s in a_item.select("span")]
            fecha_pub = spans[0] if spans and re.fullmatch(r"\d{4}-\d{2}-\d{2}", spans[0]) else ""
            resumen = spans[1] if len(spans) > 1 else ""
            url_pdf = f"{BASE_URL}/wp-content/plugins/osc-informes/assets/pdf/{ev_id}.pdf"
            url_portada = ""

            det_bytes = fetch_html(href, delay_seconds=request_delay)
            if det_bytes:
                dsoup = BeautifulSoup(det_bytes, "html.parser")
                res_el = dsoup.select_one(".osc-inf-resumen")
                if res_el:
                    resumen = sanitize_ipi_text(res_el.get_text(" ", strip=True))
                pdf_el = dsoup.select_one(".osc-inf-acciones a[href*='.pdf' i]")
                if pdf_el and pdf_el.get("href"):
                    url_pdf = urljoin(BASE_URL, pdf_el["href"].strip())
                img_el = dsoup.select_one(".osc-inf-portada img")
                if img_el and img_el.get("src") and not img_el["src"].startswith("data:"):
                    url_portada = urljoin(BASE_URL, img_el["src"].strip())
            elif pid in prior_by_id:
                logging.warning(
                    "Fallo descargando detalle de %s (%s); preservando metadatos previos.",
                    pid,
                    href,
                )
                preserved = dict(prior_by_id[pid])
                if not preserved.get("titulo") and titulo:
                    preserved["titulo"] = titulo
                collected[pid] = preserved
                continue

            collected[pid] = {
                "id_publicacion": pid,
                "tipo_documento": "informe_sismico",
                "anio": year,
                "mes": "",
                "titulo": titulo,
                "resumen": resumen,
                "fecha_publicacion": fecha_pub,
                "id_evento_relacionado": ev_id,
                "url_pagina": href,
                "url_pdf": url_pdf,
                "url_portada": url_portada,
                "content_length_bytes": None,
                "http_status": None,
                "fuente": "observatorio_san_calixto",
                "capturado_en": now_str,
            }

    # 2. Boletines Mensuales (2016-04..current_year-current_month)
    for year in years_mensuales:
        start_m = 4 if year == 2016 else 1
        end_m = current_month if year == current_year else 12
        for month in range(start_m, end_m + 1):
            pid = f"bol_mensual_{year}_{month:02d}"
            visor_url = f"{DOCUMENTACION_URL}?vista=visor&anio_bol={year}&mes_bol={month:02d}"
            html_bytes = fetch_html(visor_url, delay_seconds=request_delay)
            if not html_bytes:
                continue
            soup = BeautifulSoup(html_bytes, "html.parser")
            header = soup.select_one(".osc-bol-visor-header")
            if not header:
                continue
            pdf_el = header.select_one("a[href*='.pdf' i]")
            if not pdf_el or not pdf_el.get("href"):
                continue
            title_el = header.select_one(".osc-bol-visor-titulo")
            titulo = sanitize_ipi_text(title_el.get_text(" ", strip=True)) if title_el else f"Boletín Mensual {year}-{month:02d}"
            url_pdf = urljoin(BASE_URL, pdf_el["href"].strip())
            collected[pid] = {
                "id_publicacion": pid,
                "tipo_documento": "boletin_mensual",
                "anio": year,
                "mes": month,
                "titulo": titulo,
                "resumen": "",
                "fecha_publicacion": "",
                "id_evento_relacionado": "",
                "url_pagina": visor_url,
                "url_pdf": url_pdf,
                "url_portada": "",
                "content_length_bytes": None,
                "http_status": None,
                "fuente": "observatorio_san_calixto",
                "capturado_en": now_str,
            }

    # 3. Boletines Anuales
    for year in years_anuales:
        pid = f"bol_anual_{year}"
        visor_url = f"{DOCUMENTACION_URL}?vista=visor&anio={year}"
        html_bytes = fetch_html(visor_url, delay_seconds=request_delay)
        if not html_bytes:
            continue
        soup = BeautifulSoup(html_bytes, "html.parser")
        header = soup.select_one(".osc-bolanual-visor-header")
        if not header:
            continue
        pdf_el = header.select_one("a[href*='.pdf' i]")
        if not pdf_el or not pdf_el.get("href"):
            continue
        title_el = header.select_one(".osc-bolanual-visor-titulo")
        titulo = sanitize_ipi_text(title_el.get_text(" ", strip=True)) if title_el else f"Boletín Anual Sismicidad Bolivia {year}"
        url_pdf = urljoin(BASE_URL, pdf_el["href"].strip())
        collected[pid] = {
            "id_publicacion": pid,
            "tipo_documento": "boletin_anual",
            "anio": year,
            "mes": "",
            "titulo": titulo,
            "resumen": "",
            "fecha_publicacion": "",
            "id_evento_relacionado": "",
            "url_pagina": visor_url,
            "url_pdf": url_pdf,
            "url_portada": "",
            "content_length_bytes": None,
            "http_status": None,
            "fuente": "observatorio_san_calixto",
            "capturado_en": now_str,
        }

    # 4. Boletines Especiales (/publicaciones/)
    pub_bytes = fetch_html(PUBLICACIONES_URL, delay_seconds=request_delay)
    if pub_bytes:
        soup = BeautifulSoup(pub_bytes, "html.parser")
        for card in soup.select(".osc-pub-card"):
            title_el = card.select_one(".osc-pub-titulo")
            res_el = card.select_one(".osc-pub-resumen")
            pdf_el = card.select_one("a[href*='.pdf' i]")
            img_el = card.select_one("img")
            if not pdf_el or not pdf_el.get("href"):
                continue
            titulo = sanitize_ipi_text(title_el.get_text(" ", strip=True)) if title_el else "Boletín Especial"
            resumen = sanitize_ipi_text(res_el.get_text(" ", strip=True)) if res_el else ""
            # Extraer fecha de la primera línea del resumen si existe (evita errata 2017 en cuerpo de 2016)
            first_line = sanitize_ipi_text(res_el.get_text("\n", strip=True).split("\n")[0]) if res_el else ""
            fecha_pub = parse_spanish_date(first_line) or ""
            m_year = re.search(r"\b(20\d{2})\b", titulo)
            anio = int(m_year.group(1)) if m_year else (int(fecha_pub[:4]) if fecha_pub else current_year)
            # Slug corto y limpio compatible con patrón
            short_slug = slugify_ascii(titulo).replace("boletin_especial_", "")
            pid = f"bol_esp_{short_slug}"
            collected[pid] = {
                "id_publicacion": pid,
                "tipo_documento": "boletin_especial",
                "anio": anio,
                "mes": "",
                "titulo": titulo,
                "resumen": resumen,
                "fecha_publicacion": fecha_pub,
                "id_evento_relacionado": "",
                "url_pagina": PUBLICACIONES_URL,
                "url_pdf": urljoin(BASE_URL, pdf_el["href"].strip()),
                "url_portada": urljoin(BASE_URL, img_el["src"].strip()) if img_el and img_el.get("src") else "",
                "content_length_bytes": None,
                "http_status": None,
                "fuente": "observatorio_san_calixto",
                "capturado_en": now_str,
            }

    # 5. Normativa, Amenaza Sísmica y Prevención (SOLO documentos sísmicos)
    normative_pages = [
        ("norm_nbds", NBDS_URL, "Norma Boliviana de Diseño Sísmico (NBDS)", 2023),
        ("norm_pshbo_475", PSHBO_URL, "Mapa Probabilístico de Amenaza Sísmica de Bolivia (PSHBO-475)", 2019),
    ]
    for pid, page_url, default_title, default_year in normative_pages:
        pbytes = fetch_html(page_url, delay_seconds=request_delay)
        if not pbytes:
            continue
        soup = BeautifulSoup(pbytes, "html.parser")
        art = soup.select_one("article .entry-content")
        pdf_el = (art.select_one("a[href*='.pdf' i]") if art else None) or soup.select_one("a[href*='.pdf' i]")
        if not pdf_el or not pdf_el.get("href"):
            continue
        img_el = soup.select_one("[class*='portada'] img")
        resumen = ""
        if art:
            # Primer párrafo relevante para resumen conciso
            for p_tag in art.find_all("p"):
                txt = sanitize_ipi_text(p_tag.get_text(" ", strip=True))
                if len(txt) >= 60:
                    resumen = txt[:600]
                    break
        collected[pid] = {
            "id_publicacion": pid,
            "tipo_documento": "normativa_prevencion",
            "anio": default_year,
            "mes": "",
            "titulo": default_title,
            "resumen": resumen,
            "fecha_publicacion": "",
            "id_evento_relacionado": "",
            "url_pagina": page_url,
            "url_pdf": urljoin(BASE_URL, pdf_el["href"].strip()),
            "url_portada": urljoin(BASE_URL, img_el["src"].strip()) if img_el and img_el.get("src") else "",
            "content_length_bytes": None,
            "http_status": None,
            "fuente": "observatorio_san_calixto",
            "capturado_en": now_str,
        }

    # Guías de prevención sísmica en /cultura/ (excluyendo /prevencion/politicas_prevencion.pdf no sísmico)
    cultura_bytes = fetch_html(CULTURA_URL, delay_seconds=request_delay)
    if cultura_bytes:
        csoup = BeautifulSoup(cultura_bytes, "html.parser")
        meta_pub = csoup.select_one("meta[property='article:published_time']")
        cultura_year = int(meta_pub["content"][:4]) if meta_pub and meta_pub.get("content", "")[:4].isdigit() else current_year
        for card in csoup.select(".osc-libro-card"):
            pdf_el = card.select_one("a[href*='.pdf' i]")
            if not pdf_el or not pdf_el.get("href"):
                continue
            url_pdf = urljoin(BASE_URL, pdf_el["href"].strip())
            if "politicas_prevencion" in url_pdf.lower():
                continue
            title_el = card.select_one(".osc-libro-titulo")
            desc_el = card.select_one(".osc-libro-descripcion")
            img_el = card.select_one("img")
            titulo = sanitize_ipi_text(title_el.get_text(" ", strip=True)) if title_el else "Guía de prevención sísmica"
            resumen = sanitize_ipi_text(desc_el.get_text(" ", strip=True)) if desc_el else ""
            pid = f"norm_{slugify_ascii(Path(urlparse(url_pdf).path).stem)}"
            collected[pid] = {
                "id_publicacion": pid,
                "tipo_documento": "normativa_prevencion",
                "anio": cultura_year,
                "mes": "",
                "titulo": titulo,
                "resumen": resumen,
                "fecha_publicacion": "",
                "id_evento_relacionado": "",
                "url_pagina": CULTURA_URL,
                "url_pdf": url_pdf,
                "url_portada": urljoin(BASE_URL, img_el["src"].strip()) if img_el and img_el.get("src") else "",
                "content_length_bytes": None,
                "http_status": None,
                "fuente": "observatorio_san_calixto",
                "capturado_en": now_str,
            }

    # Ejecutar HEAD sobre PDFs nuevos o sin metadatos HTTP previos
    head_targets = [
        rec for rec in collected.values()
        if rec.get("http_status") is None
        or str(rec.get("http_status", "")).strip() == ""
        or rec.get("capturado_en") == now_str
    ]
    logging.info("publicaciones_osc: ejecutando HTTP HEAD en %d/%d PDFs...", len(head_targets), len(collected))
    for rec in tqdm(head_targets, desc="HEAD publicaciones PDF"):
        prior = prior_by_id.get(rec["id_publicacion"], {})
        prev_status = str(prior.get("http_status", "")).strip()
        prev_url = str(prior.get("url_pdf", "")).strip()
        cur_url = str(rec.get("url_pdf", "")).strip()
        meta = head_metadata(rec["url_pdf"], delay=request_delay)
        if meta["http_status"] is None and prev_status == "200" and cur_url and prev_url == cur_url:
            logging.warning("Fallo transitorio HEAD PDF para %s; preservando HTTP 200 previo.", rec["id_publicacion"])
            rec["http_status"] = prior.get("http_status")
            rec["content_length_bytes"] = prior.get("content_length_bytes")
            continue
        rec["http_status"] = meta["http_status"]
        rec["content_length_bytes"] = meta["content_length_bytes"]

    tipo_order = {
        "informe_sismico": 0,
        "boletin_mensual": 1,
        "boletin_anual": 2,
        "boletin_especial": 3,
        "normativa_prevencion": 4,
    }
    rows_sorted = sorted(
        collected.values(),
        key=lambda r: (
            tipo_order.get(str(r.get("tipo_documento", "")), 9),
            -int(r.get("anio") or 0),
            -int(r.get("mes") or 0),
            str(r.get("id_publicacion", "")),
        ),
    )

    _write_csv_and_parquet(
        rows_sorted,
        PUBLICACIONES_COLUMNS,
        data_dir,
        "publicaciones_osc",
        output_formats,
        int_cols=("anio", "mes", "id_evento_relacionado", "content_length_bytes", "http_status"),
    )
    return pd.DataFrame(rows_sorted, columns=PUBLICACIONES_COLUMNS)


def extract_glosario_sismico(
    *,
    data_dir: Path,
    output_formats: list[str],
    request_delay: float = 0.2,
) -> pd.DataFrame:
    """Extrae el glosario sísmico alfabético A–Z desde las pestañas Kadence de `/cultura/`."""
    html_bytes = fetch_html(CULTURA_URL, retries=3, delay_seconds=request_delay)
    if not html_bytes:
        raise RuntimeError("No se pudo descargar /cultura/ para extraer el glosario sísmico")

    soup = BeautifulSoup(html_bytes, "html.parser")
    tabs = soup.select(".kt-tabs-title-list li")
    panes = soup.select(".kt-tabs-content-wrap > div")
    if not tabs or len(tabs) != len(panes):
        raise RuntimeError(f"Estructura inesperada de pestañas en /cultura/: tabs={len(tabs)}, panes={len(panes)}")

    now_str = utc_now_str()
    rows: list[dict[str, Any]] = []
    used_slugs: set[str] = set()

    for tab, pane in zip(tabs, panes):
        letra_raw = sanitize_ipi_text(tab.get_text(" ", strip=True)).upper()
        letra = letra_raw[:1] if letra_raw else ""
        if not re.fullmatch(r"[A-Z]", letra):
            continue

        # Parsear cada <strong>Término:</strong> definición (separados por <br>)
        for p_tag in pane.find_all("p"):
            strongs = p_tag.find_all("strong")
            if not strongs:
                continue
            for st in strongs:
                termino_raw = sanitize_ipi_text(st.get_text(" ", strip=True))
                termino = termino_raw.rstrip(":").strip()
                if not termino:
                    continue
                def_parts: list[str] = []
                sib = st.next_sibling
                while sib is not None and getattr(sib, "name", None) not in ("br", "strong"):
                    if isinstance(sib, str):
                        def_parts.append(sib)
                    else:
                        def_parts.append(sib.get_text(" ", strip=True))
                    sib = sib.next_sibling
                definicion = sanitize_ipi_text(" ".join(def_parts)).lstrip(": ").strip()
                if not definicion:
                    continue

                base_slug = slugify_ascii(termino)
                slug = base_slug
                suffix = 2
                while slug in used_slugs:
                    slug = f"{base_slug}_{suffix}"
                    suffix += 1
                used_slugs.add(slug)

                rows.append({
                    "slug": slug,
                    "letra": letra,
                    "termino": termino,
                    "definicion": definicion,
                    "url_fuente": f"{CULTURA_URL}#tab-{letra.lower()}",
                    "fuente": "observatorio_san_calixto",
                    "capturado_en": now_str,
                })

    rows.sort(key=lambda r: (r["letra"], r["slug"]))
    logging.info("glosario_sismico: %d términos extraídos en %d letras.", len(rows), len({r["letra"] for r in rows}))

    _write_csv_and_parquet(
        rows,
        GLOSARIO_COLUMNS,
        data_dir,
        "glosario_sismico",
        output_formats,
    )
    return pd.DataFrame(rows, columns=GLOSARIO_COLUMNS)


class _StringTimestampSafeLoader(yaml.SafeLoader):
    """YAML SafeLoader que conserva marcas de tiempo RFC 3339 como cadenas."""


_StringTimestampSafeLoader.yaml_implicit_resolvers = {
    ch: [(tag, rx) for tag, rx in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for ch, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}

ODKN_DATASET_CONFIG: dict[str, dict[str, Any]] = {
    "sismology": {
        "doc": "datasets/sismologia_bolivia.md",
        "temporal_col": "fecha_hora_utc",
        "temporal_fmt": "%Y-%m-%dT%H:%M:%SZ",
        "assets": ("data/sismology.csv", "data/sismology.parquet", "data/sismology.schema.json", "data/datapackage.yaml"),
    },
    "sismology_preliminar": {
        "doc": "datasets/sismologia_preliminar.md",
        "temporal_col": "fecha_hora_utc",
        "temporal_fmt": "%Y-%m-%dT%H:%M:%SZ",
        "assets": ("data/sismology_preliminar.csv", "data/sismology_preliminar.parquet", "data/sismology_preliminar.schema.json"),
    },
    "estaciones_sismicas": {
        "doc": "datasets/estaciones_sismicas.md",
        "temporal_col": None,
        "temporal_fmt": None,
        "assets": ("data/estaciones_sismicas.csv", "data/estaciones_sismicas.parquet", "data/estaciones_sismicas.schema.json"),
    },
    "registros_helicorders": {
        "doc": "datasets/registros_helicorders.md",
        "temporal_col": "fecha_sismograma",
        "temporal_fmt": "%Y-%m-%d",
        "assets": ("data/registros_helicorders.csv", "data/registros_helicorders.parquet", "data/registros_helicorders.schema.json"),
    },
    "publicaciones_osc": {
        "doc": "datasets/publicaciones_osc.md",
        "temporal_col": "fecha_publicacion",
        "temporal_fmt": "%Y-%m-%d",
        "assets": ("data/publicaciones_osc.csv", "data/publicaciones_osc.parquet", "data/publicaciones_osc.schema.json"),
    },
    "glosario_sismico": {
        "doc": "datasets/glosario_sismico.md",
        "temporal_col": None,
        "temporal_fmt": None,
        "assets": ("data/glosario_sismico.csv", "data/glosario_sismico.parquet", "data/glosario_sismico.schema.json"),
    },
}


def _compute_file_integrity(file_path: Path) -> tuple[str, int]:
    """Calcula el resumen SHA-256 hexadecimal en minúsculas y el tamaño en bytes de un archivo."""
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest(), os.path.getsize(file_path)


def _update_odkn_asset_section_lines(
    section_lines: list[str],
    integrity_map: dict[str, tuple[str, int]],
) -> list[str]:
    """Actualiza sha256 y byte_size de forma quirúrgica en listas YAML sin alterar comillas."""
    if not section_lines or not integrity_map:
        return section_lines

    item_indent: int | None = None
    for line in section_lines:
        stripped = line.lstrip(" ")
        if stripped.startswith("- "):
            item_indent = len(line) - len(stripped)
            break
    if item_indent is None:
        return section_lines

    items: list[list[str]] = []
    prefix_lines: list[str] = []
    current_item: list[str] | None = None

    for line in section_lines:
        stripped = line.lstrip(" ")
        indent = len(line) - len(stripped)
        if stripped.startswith("- ") and indent == item_indent:
            if current_item is not None:
                items.append(current_item)
            current_item = [line]
        elif current_item is not None:
            current_item.append(line)
        else:
            prefix_lines.append(line)
    if current_item is not None:
        items.append(current_item)

    path_re = re.compile(r'^\s*(?:-\s+)?path:\s*[\'"]?([^\'"#\s]+)[\'"]?')
    sha_re = re.compile(r'^(\s*(?:-\s+)?sha256:\s*)([\'"]?)([^\'"#\n]*)([\'"]?)(\s*(?:#.*)?)$')
    size_re = re.compile(r'^(\s*(?:-\s+)?byte_size:\s*)(\d+)(\s*(?:#.*)?)$')

    updated_items: list[list[str]] = []
    for item_lines in items:
        matched_asset: tuple[str, int] | None = None
        for line in item_lines:
            m_path = path_re.match(line)
            if m_path:
                norm_path = m_path.group(1).lstrip("/")
                if norm_path in integrity_map:
                    matched_asset = integrity_map[norm_path]
                break
        if matched_asset is None:
            updated_items.append(item_lines)
            continue

        digest, byte_size = matched_asset
        new_item_lines: list[str] = []
        for line in item_lines:
            m_sha = sha_re.match(line)
            if m_sha:
                new_item_lines.append(f"{m_sha.group(1)}{m_sha.group(2)}{digest}{m_sha.group(4)}{m_sha.group(5)}")
                continue
            m_size = size_re.match(line)
            if m_size:
                new_item_lines.append(f"{m_size.group(1)}{byte_size}{m_size.group(3)}")
                continue
            new_item_lines.append(line)
        updated_items.append(new_item_lines)

    result = list(prefix_lines)
    for item_lines in updated_items:
        result.extend(item_lines)
    return result


def _update_odkn_frontmatter_text(
    fm_text: str,
    start_iso: str | None,
    end_iso: str | None,
    integrity_map: dict[str, tuple[str, int]],
) -> str:
    """Actualiza de forma quirúrgica el frontmatter YAML preservando comillas y comentarios.

    Nunca utiliza `yaml.safe_dump()` como fallback (evita eliminar comillas de `"0.3"` o `"TLP:CLEAR"`),
    ni crea/modifica `verified[]` ni `stale_after`.
    """
    lines = fm_text.splitlines()
    out_lines: list[str] = []

    in_x_odkn = False
    x_odkn_child_indent: int | None = None
    current_section: str | None = None
    in_temporal = False
    temporal_indent: int | None = None

    start_re = re.compile(r'^(\s*start:\s*)([\'"]?)([^\'"#\n]*)([\'"]?)(\s*(?:#.*)?)$')
    end_re = re.compile(r'^(\s*end:\s*)([\'"]?)([^\'"#\n]*)([\'"]?)(\s*(?:#.*)?)$')

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()
        indent = len(line) - len(line.lstrip(" "))

        if stripped and not stripped.startswith("#"):
            if indent == 0:
                in_x_odkn = stripped == "x-odkn:"
                x_odkn_child_indent = None
                current_section = None
                in_temporal = False
                temporal_indent = None
                out_lines.append(line)
                i += 1
                continue

            if in_x_odkn:
                if x_odkn_child_indent is None:
                    x_odkn_child_indent = indent
                if indent == x_odkn_child_indent:
                    m_sec = re.match(r"^([A-Za-z0-9_-]+):\s*", stripped)
                    current_section = m_sec.group(1) if m_sec else None
                    in_temporal = False
                    temporal_indent = None
                    out_lines.append(line)
                    i += 1
                    if current_section in ("distributions", "metadata", "contracts"):
                        sec_block: list[str] = []
                        while i < n:
                            next_line = lines[i]
                            next_stripped = next_line.strip()
                            next_indent = len(next_line) - len(next_line.lstrip(" "))
                            if next_stripped and not next_stripped.startswith("#") and next_indent <= x_odkn_child_indent:
                                break
                            sec_block.append(next_line)
                            i += 1
                        out_lines.extend(_update_odkn_asset_section_lines(sec_block, integrity_map))
                    continue

                if current_section == "coverage" and start_iso and end_iso:
                    if stripped == "temporal:":
                        in_temporal = True
                        temporal_indent = indent
                        out_lines.append(line)
                        i += 1
                        continue
                    if in_temporal and temporal_indent is not None:
                        if indent <= temporal_indent:
                            in_temporal = False
                            temporal_indent = None
                        else:
                            m_start = start_re.match(line)
                            if m_start:
                                quote = m_start.group(2) if m_start.group(2) in ("'", '"') else '"'
                                out_lines.append(f"{m_start.group(1)}{quote}{start_iso}{quote}{m_start.group(5)}")
                                i += 1
                                continue
                            m_end = end_re.match(line)
                            if m_end:
                                quote = m_end.group(2) if m_end.group(2) in ("'", '"') else '"'
                                out_lines.append(f"{m_end.group(1)}{quote}{end_iso}{quote}{m_end.group(5)}")
                                i += 1
                                continue

        out_lines.append(line)
        i += 1

    candidate_text = "\n".join(out_lines)
    parsed = yaml.load(candidate_text, Loader=_StringTimestampSafeLoader)
    if not isinstance(parsed, dict):
        raise ValueError("El frontmatter YAML actualizado no es un mapeo válido.")

    # Verificar coherencia sin reescribir con yaml.safe_dump
    x_odkn = parsed.get("x-odkn")
    if isinstance(x_odkn, dict):
        if start_iso and end_iso:
            cov = x_odkn.get("coverage", {})
            temp = cov.get("temporal", {}) if isinstance(cov, dict) else {}
            if isinstance(temp, dict) and (temp.get("start") != start_iso or temp.get("end") != end_iso):
                logging.warning("No se pudo actualizar coverage.temporal de forma quirúrgica; se conserva el frontmatter sin safe_dump.")
        for sec_name in ("distributions", "metadata", "contracts"):
            entries = x_odkn.get(sec_name)
            if not isinstance(entries, list):
                continue
            for entry in entries:
                if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
                    continue
                norm_path = entry["path"].lstrip("/")
                if norm_path not in integrity_map:
                    continue
                digest, byte_size = integrity_map[norm_path]
                if "sha256" in entry and entry["sha256"] != digest:
                    logging.warning("SHA-256 sin actualizar quirúrgicamente para %s en %s", norm_path, sec_name)
                if "byte_size" in entry and entry["byte_size"] != byte_size:
                    logging.warning("byte_size sin actualizar quirúrgicamente para %s en %s", norm_path, sec_name)

    return candidate_text


def sync_odkn_metadata(
    df: pd.DataFrame | dict[str, pd.DataFrame],
    repo_dir: Path,
    *,
    dataset_key: str = "sismology",
) -> None:
    """Sincroniza metadatos ODKN v0.4 (`sha256`, `byte_size`, `coverage.temporal`) y `.odkn/drift/`.

    Acepta un único DataFrame (`dataset_key`) o un diccionario `{dataset_key: DataFrame}`.
    Nunca modifica `datasets/sismologia_bolivia_historica.md` ni usa `yaml.safe_dump`.
    """
    frames = df if isinstance(df, dict) else {dataset_key: df}
    updated_any = False

    for key, frame in frames.items():
        if key in FROZEN_DATASETS:
            continue
        cfg = ODKN_DATASET_CONFIG.get(key)
        if not cfg:
            continue
        dataset_md = repo_dir / cfg["doc"]
        if not dataset_md.is_file():
            logging.info("Concepto %s aún no existe; omitiendo sincronización.", cfg["doc"])
            continue

        start_iso: str | None = None
        end_iso: str | None = None
        tcol = cfg["temporal_col"]
        tfmt = cfg["temporal_fmt"]
        if tcol and tfmt and frame is not None and not frame.empty and tcol in frame.columns:
            valid = pd.to_datetime(frame[tcol], format="mixed", utc=True, errors="coerce").dropna()
            if not valid.empty:
                start_iso = valid.min().strftime(tfmt)
                end_iso = valid.max().strftime(tfmt)

        integrity_map: dict[str, tuple[str, int]] = {}
        for rel_path in cfg["assets"]:
            asset_path = repo_dir / rel_path
            if asset_path.is_file():
                integrity_map[rel_path] = _compute_file_integrity(asset_path)

        try:
            content = dataset_md.read_text(encoding="utf-8")
            fm_match = re.match(r"^---\r?\n(.*?)\r?\n(---\r?\n.*)\Z", content, flags=re.DOTALL)
            if not fm_match:
                logging.warning("Frontmatter YAML no encontrado en %s; omitiendo.", dataset_md)
                continue
            updated_fm = _update_odkn_frontmatter_text(fm_match.group(1), start_iso, end_iso, integrity_map)
            new_content = f"---\n{updated_fm}\n{fm_match.group(2)}"
            with open(dataset_md, "w", encoding="utf-8", newline="\n") as f:
                f.write(new_content)
            updated_any = True
            logging.info(
                "Metadatos ODKN actualizados en %s (temporal: %s..%s, activos: %d)",
                cfg["doc"],
                start_iso,
                end_iso,
                len(integrity_map),
            )
        except Exception as exc:
            logging.warning("No se pudo actualizar %s: %s", dataset_md, exc)

    if updated_any:
        odkn_bin = shutil.which("odkn")
        if odkn_bin:
            try:
                result = subprocess.run(
                    [odkn_bin, "profile", str(repo_dir)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if result.returncode == 0:
                    logging.info("Perfil de deriva ODKN actualizado en .odkn/drift/.")
                else:
                    logging.warning("odkn profile devolvió código %d: %s", result.returncode, (result.stderr or result.stdout).strip())
            except Exception as exc:
                logging.warning("Error ejecutando 'odkn profile': %s", exc)
        else:
            logging.info("CLI 'odkn' no instalada en PATH; omitiendo actualización de .odkn/drift/.")


# Alias de compatibilidad retroactiva
sync_okf_metadata = sync_odkn_metadata


def parse_datasets_arg(raw: str) -> list[str]:
    """Resuelve el argumento --datasets ('default', 'all' o lista separada por coma)."""
    token = raw.strip().lower()
    if not token:
        raise ValueError("El argumento --datasets no puede estar vacío.")
    if token == "default":
        return list(DEFAULT_DATASETS)
    if token == "all":
        return list(ALL_ACTIVE_DATASETS)
    requested = [x.strip().lower() for x in raw.split(",") if x.strip()]
    if not requested:
        raise ValueError("El argumento --datasets no contiene ningún dataset válido.")
    for name in requested:
        if name in FROZEN_DATASETS:
            raise ValueError(f"El dataset '{name}' está congelado y nunca debe ser modificado por el extractor.")
        if name not in ALL_ACTIVE_DATASETS:
            raise ValueError(f"Dataset desconocido '{name}'. Válidos: {', '.join(ALL_ACTIVE_DATASETS)}, default, all.")
    # Eliminar duplicados preservando orden
    return list(dict.fromkeys(requested))


def run_pipeline(
    mode: str = "incremental",
    max_pages: int = 0,
    output_dir: Path = OSC_BUNDLE_ROOT / "data",
    base_name: str = "sismology",
    output_formats: list[str] | None = None,
    workers: int = 4,
    update_metadata: bool = True,
    datasets: list[str] | None = None,
    checkpoint_dir: Path | None = None,
    request_delay: float = 0.08,
) -> dict[str, pd.DataFrame]:
    """Ejecuta el pipeline multi-dataset de extracción soberana e integración ODKN v0.4."""
    base_name = _validate_base_name(base_name)
    if output_formats is None:
        output_formats = ["csv", "parquet"]
    if datasets is None:
        datasets = list(DEFAULT_DATASETS)

    _waf_abort_event.clear()
    results: dict[str, pd.DataFrame] = {}

    try:
        if "estaciones_sismicas" in datasets or "registros_helicorders" in datasets:
            est_df, heli_df = extract_estaciones_and_helicorders(
                want_estaciones="estaciones_sismicas" in datasets,
                want_helicorders="registros_helicorders" in datasets,
                mode=mode,
                data_dir=output_dir,
                output_formats=output_formats,
                request_delay=request_delay,
            )
            if est_df is not None:
                results["estaciones_sismicas"] = est_df
            if heli_df is not None:
                results["registros_helicorders"] = heli_df

        if "glosario_sismico" in datasets:
            results["glosario_sismico"] = extract_glosario_sismico(
                data_dir=output_dir,
                output_formats=output_formats,
                request_delay=request_delay,
            )

        if "publicaciones_osc" in datasets:
            results["publicaciones_osc"] = extract_publicaciones_osc(
                mode=mode,
                full_years=(mode != "incremental") or (set(datasets) == set(ALL_ACTIVE_DATASETS)),
                data_dir=output_dir,
                output_formats=output_formats,
                request_delay=request_delay,
            )

        if "sismology_preliminar" in datasets:
            results["sismology_preliminar"] = extract_sismology_preliminar(
                mode=mode,
                data_dir=output_dir,
                output_formats=output_formats,
                request_delay=request_delay,
            )

        if "sismology" in datasets:
            results["sismology"] = extract_sismology(
                mode=mode,
                data_dir=output_dir,
                base_name=base_name,
                output_formats=output_formats,
                workers=workers,
                max_pages=max_pages,
                checkpoint_dir=checkpoint_dir,
                request_delay=request_delay,
            )

        if update_metadata and results:
            if output_dir.resolve() != (OSC_BUNDLE_ROOT / "data").resolve():
                logging.warning(
                    "Omitiendo sync_odkn_metadata(): --data-dir (%s) difiere de %s.",
                    output_dir.resolve(),
                    (OSC_BUNDLE_ROOT / "data").resolve(),
                )
            else:
                sync_frames = dict(results)
                if base_name != "sismology" and "sismology" in sync_frames:
                    logging.warning(
                        "Omitiendo metadatos ODKN de 'sismology': --base-name (%s) difiere de 'sismology'.",
                        base_name,
                    )
                    sync_frames.pop("sismology", None)
                if sync_frames:
                    sync_odkn_metadata(sync_frames, OSC_BUNDLE_ROOT)
    finally:
        _close_all_sessions()

    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extractor soberano de sismología de Bolivia (Observatorio San Calixto, WordPress v2) en formato ODKN v0.4."
    )
    parser.add_argument(
        "--mode",
        choices=["incremental", "full-refresh", "brute-force"],
        default="incremental",
        help="Modo de ejecución: 'incremental' (por defecto), 'full-refresh', o 'brute-force'.",
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default=str(OSC_BUNDLE_ROOT / "data"),
        help="Directorio de destino para los artefactos de datos (por defecto 'bundles/osc/data/').",
    )
    parser.add_argument(
        "--base-name",
        type=str,
        default="sismology",
        help="Nombre base del catálogo validado activo (por defecto 'sismology').",
    )
    parser.add_argument(
        "--format",
        type=str,
        default="csv,parquet",
        help="Formatos de exportación separados por coma (ej. 'csv,parquet').",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=0,
        help="Límite máximo de bloques de 20 eventos a descargar en sismology (0 = sin límite).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Número de hilos concurrentes para descarga de /detalle-sismo/ (por defecto 4).",
    )
    parser.add_argument(
        "--no-metadata-update",
        action="store_true",
        help="Desactivar sincronización automática de datasets/*.md y .odkn/drift/.",
    )
    parser.add_argument(
        "--datasets",
        type=str,
        default="default",
        help="Conjunto a extraer: 'default' (sismology,sismology_preliminar,registros_helicorders,publicaciones_osc), 'all' (+estaciones_sismicas,glosario_sismico), o lista separada por coma.",
    )
    parser.add_argument(
        "--checkpoint-dir",
        type=str,
        default="",
        help="Directorio externo opcional para cache JSONL de reanudación (nunca dentro del repo).",
    )
    parser.add_argument(
        "--request-delay",
        type=float,
        default=0.08,
        help="Pausa base cortés (segundos) antes de cada descarga en /detalle-sismo/.",
    )
    parser.add_argument(
        "--confirm-osc-authorization",
        action="store_true",
        help=(
            "Requerido (fail-closed): confirma permiso previo por escrito del Observatorio San Calixto "
            "(osc@osc.org.bo) conforme a §3 y §5 de https://osc.org.bo/terminos-y-condiciones-de-uso/ (2026-12-21)."
        ),
    )

    args = parser.parse_args()
    if not args.confirm_osc_authorization:
        logging.error(
            "Extracción automatizada suspendida desde 2026-12-24: los Términos y Condiciones de Uso del "
            "Observatorio San Calixto (https://osc.org.bo/terminos-y-condiciones-de-uso/, 2026-12-21, §3 y §5) "
            "prohíben la extracción automatizada de datos sin permiso previo por escrito (osc@osc.org.bo). "
            "Si cuenta con autorización escrita, ejecute con --confirm-osc-authorization."
        )
        sys.exit(2)

    base_name = _validate_base_name(args.base_name)
    datasets = parse_datasets_arg(args.datasets)
    output_dir = Path(args.data_dir).resolve()
    formats = [f.strip() for f in args.format.split(",") if f.strip()]
    cp_dir = Path(args.checkpoint_dir).resolve() if args.checkpoint_dir else None

    logging.info(
        "Ejecutando pipeline en %s (modo=%s, datasets=%s, salida=%s, workers=%d)...",
        REPO_ROOT,
        args.mode,
        ",".join(datasets),
        output_dir,
        args.workers,
    )

    run_pipeline(
        mode=args.mode,
        max_pages=args.max_pages,
        output_dir=output_dir,
        base_name=base_name,
        output_formats=formats,
        workers=args.workers,
        update_metadata=not args.no_metadata_update,
        datasets=datasets,
        checkpoint_dir=cp_dir,
        request_delay=args.request_delay,
    )


if __name__ == "__main__":
    main()
