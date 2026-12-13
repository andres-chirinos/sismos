#!/usr/bin/env python3
"""Extracción y actualización autónoma del catálogo de sismos del Observatorio San Calixto (Bolivia).

Este script opera como pipeline soberano de extracción para el repositorio `sismos`,
cumpliendo con la especificación de datos abiertos ODKN v0.4 sobre OKF v0.3.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import time
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import StringIO
from pathlib import Path
from typing import Any

import pandas as pd
import requests
import yaml
from bs4 import BeautifulSoup
from tqdm.auto import tqdm

warnings.filterwarnings('ignore')

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

REPO_ROOT = Path(__file__).resolve().parent

HEADERS = {
    "Host": "www.osc.org.bo",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:149.0) Gecko/20100101 Firefox/149.0",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Connection": "keep-alive",
}

BASE_URL = "https://www.osc.org.bo/index.php/es/"

TARGET_COLUMNS = [
    'enlace_detalle',
    'magnitud',
    'region_base',
    'profundidad',
    'distancia_epicentral',
    'observaciones',
    'responsable',
    'referencias',
    'latitud',
    'longitud',
    'fecha_hora_registro',
    'fuente'
]


def fetch_html(url: str, retries: int = 3, delay_seconds: int = 2) -> bytes | None:
    """Descarga el HTML de una URL con reintentos y tolerancia a fallos."""
    for attempt in range(1, retries + 1):
        try:
            res = requests.get(url, timeout=30, headers=HEADERS, verify=False)
            if res.status_code == 200:
                return res.content
        except Exception:
            pass
        time.sleep(delay_seconds)
    return None


def fetch_detail_page(url: str) -> dict[str, Any]:
    """Extrae la información complementaria de la página de detalle de un sismo."""
    if not url:
        return {}
    html_content = fetch_html(url)
    if not html_content:
        return {}

    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        tables = soup.find_all('table')
        if not tables:
            return {}

        target_table = next((t for t in tables if 'Magnitud' in t.text or 'Región' in t.text), tables[0])
        df_list = pd.read_html(StringIO(str(target_table)))

        if not df_list:
            return {}
        df = df_list[0].dropna(subset=[0, 1])

        keys = df.iloc[:, 0].astype(str).tolist()
        values = df.iloc[:, 1].astype(str).tolist()

        detail_dict: dict[str, Any] = {'enlace_detalle': url}
        for k, v in zip(keys, values):
            if k != v and 'M - ' not in k:
                clean_key = k.strip().lower().replace(" ", "_").replace(":", "")
                detail_dict[clean_key] = v.strip()

        return detail_dict
    except Exception as e:
        logging.debug("Error procesando detalle %s: %s", url, e)
        return {}


def get_max_id() -> int:
    """Obtiene el ID máximo desde la primera página del listado."""
    url = f"{BASE_URL}?_pagi_pg=1"
    html_content = fetch_html(url)
    if not html_content:
        return 0
    soup = BeautifulSoup(html_content, 'html.parser')
    tables = soup.find_all('table')
    if not tables:
        return 0
    target_table = next((t for t in tables if 'Magnitud (M)' in t.text or 'Fecha' in t.text), tables[-1])
    rows = target_table.find_all('tr')
    for row in rows[1:]:
        link = row.get('data-href', '')
        if 'ID=' in link:
            try:
                return int(link.split('ID=')[1].split('&')[0])
            except ValueError:
                continue
    return 0


def fetch_page_data(page_num: int) -> tuple[list[dict[str, Any]] | None, str, int]:
    """Obtiene los eventos registrados en una página del listado."""
    url = f"{BASE_URL}?_pagi_pg={page_num}"
    html_content = fetch_html(url, retries=3, delay_seconds=3)

    if not html_content:
        logging.error("Fallo al obtener la página %d", page_num)
        return None, url, 500

    soup = BeautifulSoup(html_content, 'html.parser')
    tables = soup.find_all('table')

    if not tables:
        return [], url, 200

    target_table = next((t for t in tables if 'Magnitud (M)' in t.text or 'Fecha' in t.text), tables[-1])
    rows = target_table.find_all('tr')

    if len(rows) <= 1:
        return [], url, 200

    headers = [th.text.strip() for th in rows[0].find_all(['th', 'td'])]

    data: list[dict[str, Any]] = []
    for row in rows[1:]:
        cols = row.find_all('td')
        if not cols:
            continue
        row_data = {headers[i]: col.text.strip() for i, col in enumerate(cols) if i < len(headers)}

        link = row.get('data-href', '')
        if link and link.startswith('http'):
            row_data['enlace_detalle'] = link
        elif link:
            row_data['enlace_detalle'] = "https://www.osc.org.bo" + (link if link.startswith('/') else '/' + link)
        else:
            row_data['enlace_detalle'] = None

        data.append(row_data)

    return data, url, 200


def enrich_with_details(data: list[dict[str, Any]], max_workers: int = 5) -> list[dict[str, Any]]:
    """Descarga en paralelo los enlaces de detalle para enriquecer atributos."""
    enriched_data: list[dict[str, Any]] = []

    def process_row(row: dict[str, Any]) -> dict[str, Any]:
        link = row.get('enlace_detalle')
        if link:
            details = fetch_detail_page(link)
            exclude_keys = [
                'latitud', 'longitud', 'profundidad', 'magnitud',
                'fecha', 'hora', 'fecha_y_hora', 'localización', 'enlace_detalle'
            ]
            filtered_details = {k: v for k, v in details.items() if k not in exclude_keys}
            if any(k.lower() in ('región', 'region') for k in row.keys()):
                filtered_details = {k: v for k, v in filtered_details.items() if k.lower() not in ('región', 'region')}
            return {**row, **filtered_details}
        return row

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_row, row): row for row in data}
        for future in as_completed(futures):
            try:
                enriched_data.append(future.result())
            except Exception:
                enriched_data.append(futures[future])

    return enriched_data


def clean_brute_force_data(df: pd.DataFrame) -> pd.DataFrame:
    """Limpia los campos extraídos directamente por fuerza bruta."""
    if df.empty:
        return df

    if 'localización' in df.columns:
        locs = df['localización'].str.split(';', expand=True)
        if locs.shape[1] >= 2:
            df['latitud'] = locs[0]
            df['longitud'] = locs[1]

    if 'fecha_y_hora' in df.columns:
        df['fecha_hora_registro'] = df['fecha_y_hora'].str.replace(r'\(.*\)', '', regex=True).str.strip()
        df['fecha_hora_registro'] = pd.to_datetime(df['fecha_hora_registro'], errors='coerce')

    return df


def transform_dataset(
    data: list[dict[str, Any]],
    url_source: str,
    status_code: int,
    add_metadata: bool = False,
    is_bruteforce: bool = False
) -> pd.DataFrame:
    """Estandariza los registros al esquema unificado del catálogo DataMesh."""
    if not data:
        return pd.DataFrame(columns=TARGET_COLUMNS)

    df = pd.DataFrame(data)

    if is_bruteforce:
        df = clean_brute_force_data(df)

    rename_map = {
        'Fecha': 'fecha',
        'Hora local': 'hora',
        'Latitud': 'latitud',
        'Longitud': 'longitud',
        'Profundidad (Km)': 'profundidad',
        'Magnitud (M)': 'magnitud',
        'Región': 'region_base',
        'región': 'region_base'
    }

    existing_rename = {k: v for k, v in rename_map.items() if k in df.columns}
    df = df.rename(columns=existing_rename)

    if df.columns.duplicated().any():
        seen = set()
        new_cols = {}
        for col in df.columns:
            if col not in seen:
                seen.add(col)
                matching = df.loc[:, df.columns == col]
                if matching.shape[1] > 1:
                    new_cols[col] = matching.bfill(axis=1).iloc[:, 0]
                else:
                    new_cols[col] = matching.iloc[:, 0]
        df = pd.DataFrame(new_cols, index=df.index)

    if 'fecha_hora_registro' not in df.columns:
        if 'fecha' in df.columns and 'hora' in df.columns:
            try:
                df['fecha_hora_registro'] = pd.to_datetime(
                    df['fecha'].astype(str) + ' ' + df['hora'].astype(str),
                    format='%d/%m/%Y %H:%M:%S',
                    errors='coerce'
                )
            except Exception:
                df['fecha_hora_registro'] = pd.to_datetime(
                    df['fecha'].astype(str) + ' ' + df['hora'].astype(str),
                    errors='coerce'
                )
        else:
            df['fecha_hora_registro'] = pd.NaT

    if 'profundidad' in df.columns:
        df['profundidad_raw'] = df['profundidad'].astype(str).copy()

    numeric_cols = ['latitud', 'longitud', 'profundidad', 'magnitud']
    for col in numeric_cols:
        if col in df.columns:
            extracted = df[col].astype(str).str.extract(r'([-\d\.]+)')[0]
            df[col] = pd.to_numeric(extracted, errors='coerce')
        else:
            df[col] = float('nan')

    df['fuente'] = "observatorio_san_calixto"

    if 'observaciones' not in df.columns:
        df['observaciones'] = df['region_base'].copy() if 'region_base' in df.columns else ''
    else:
        fallback = df['region_base'] if 'region_base' in df.columns else ''
        df['observaciones'] = df['observaciones'].fillna(fallback)
    df['observaciones'] = df['observaciones'].fillna('')

    if 'profundidad_raw' in df.columns:
        mask = (
            (df['profundidad'].isna() & (df['profundidad_raw'] != 'nan') & (df['profundidad_raw'] != 'None') & (df['profundidad_raw'].str.strip() != ''))
            | df['profundidad_raw'].str.contains('intermedia|superficial|profund', case=False, na=False)
        )
        df.loc[mask, 'observaciones'] = (
            df.loc[mask, 'observaciones'].astype(str) + " | Profundidad: " + df.loc[mask, 'profundidad_raw'].astype(str)
        )
        df = df.drop(columns=['profundidad_raw'])

    if add_metadata:
        data_str = json.dumps(data, ensure_ascii=False)
        df['_metadata_source'] = url_source
        df['_metadata_request_status'] = status_code
        df['_metadata_timestamp'] = datetime.datetime.now().isoformat()
        df['_metadata_unix_timestamp'] = int(datetime.datetime.now().timestamp())
        df['_metadata_hash'] = hashlib.md5(data_str.encode("utf-8")).hexdigest()

    # Asegurar todas las columnas objetivo
    for col in TARGET_COLUMNS:
        if col not in df.columns:
            df[col] = ""

    # Formatear fecha_hora_registro a string ISO/SQL limpio
    if pd.api.types.is_datetime64_any_dtype(df['fecha_hora_registro']):
        df['fecha_hora_registro'] = df['fecha_hora_registro'].dt.strftime('%Y-%m-%d %H:%M:%S')

    return df[TARGET_COLUMNS]


class _StringTimestampSafeLoader(yaml.SafeLoader):
    """YAML SafeLoader que conserva marcas de tiempo RFC 3339 como cadenas."""


_StringTimestampSafeLoader.yaml_implicit_resolvers = {
    ch: [(tag, rx) for tag, rx in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for ch, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}

ODKN_TRACKED_ASSETS = (
    "data/sismology.csv",
    "data/sismology.parquet",
    "data/datapackage.yaml",
    "data/sismology.schema.json",
)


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
    """Actualiza sha256 y byte_size en elementos de lista YAML de distributions/metadata/contracts."""
    if not section_lines or not integrity_map:
        return section_lines

    # Determinar el nivel de indentación de los elementos de lista ("- ...")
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
                new_item_lines.append(
                    f"{m_sha.group(1)}{m_sha.group(2)}{digest}{m_sha.group(4)}{m_sha.group(5)}"
                )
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
    start_iso: str,
    end_iso: str,
    integrity_map: dict[str, tuple[str, int]],
) -> str:
    """Actualiza de forma quirúrgica el frontmatter YAML de datasets/sismologia_bolivia.md.

    Preserva formato, comentarios, orden de claves y nunca crea ni modifica `verified[]` ni `stale_after`.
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
                if stripped == "x-odkn:":
                    in_x_odkn = True
                    x_odkn_child_indent = None
                    current_section = None
                    in_temporal = False
                    temporal_indent = None
                else:
                    in_x_odkn = False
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
                    m_sec = re.match(r'^([A-Za-z0-9_-]+):\s*', stripped)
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

                if current_section == "coverage":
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

    # Validar que el YAML resultante sea válido y tenga todos los campos sincronizados
    parsed = yaml.load(candidate_text, Loader=_StringTimestampSafeLoader)
    if not isinstance(parsed, dict):
        raise ValueError("El frontmatter YAML actualizado no es un mapeo válido.")

    needs_fallback = False
    x_odkn = parsed.get("x-odkn")
    if isinstance(x_odkn, dict):
        coverage = x_odkn.get("coverage")
        if isinstance(coverage, dict) and isinstance(coverage.get("temporal"), dict):
            temporal = coverage["temporal"]
            if temporal.get("start") != start_iso or temporal.get("end") != end_iso:
                temporal["start"] = start_iso
                temporal["end"] = end_iso
                needs_fallback = True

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
                    entry["sha256"] = digest
                    needs_fallback = True
                if "byte_size" in entry and entry["byte_size"] != byte_size:
                    entry["byte_size"] = byte_size
                    needs_fallback = True

    if needs_fallback:
        return yaml.safe_dump(parsed, sort_keys=False, allow_unicode=True, width=4096).rstrip("\n")

    return candidate_text


def sync_odkn_metadata(df: pd.DataFrame, repo_dir: Path) -> None:
    """Sincroniza metadatos ODKN v0.4 en datasets/sismologia_bolivia.md y .odkn/drift/.

    Actualiza cobertura temporal (zona horaria Bolivia -04:00), integridad SHA-256 y byte_size
    de los activos locales de Plano 0, preservando íntegramente el cuerpo Markdown y sin crear
    ni modificar `verified[]` ni `stale_after` (ADR D10/D14).
    """
    if df.empty or 'fecha_hora_registro' not in df.columns:
        return

    valid_dates = pd.to_datetime(df['fecha_hora_registro'], errors='coerce').dropna()
    if valid_dates.empty:
        return

    if getattr(valid_dates.dt, "tz", None) is not None:
        bolivia_tz = datetime.timezone(datetime.timedelta(hours=-4))
        valid_dates = valid_dates.dt.tz_convert(bolivia_tz)

    start_iso = valid_dates.min().strftime('%Y-%m-%dT%H:%M:%S-04:00')
    end_iso = valid_dates.max().strftime('%Y-%m-%dT%H:%M:%S-04:00')

    integrity_map: dict[str, tuple[str, int]] = {}
    for rel_path in ODKN_TRACKED_ASSETS:
        asset_path = repo_dir / rel_path
        if asset_path.is_file():
            try:
                integrity_map[rel_path] = _compute_file_integrity(asset_path)
            except Exception as e:
                logging.warning("No se pudo calcular SHA-256/byte_size de %s: %s", asset_path, e)

    dataset_md = repo_dir / "datasets" / "sismologia_bolivia.md"
    if dataset_md.is_file():
        try:
            content = dataset_md.read_text(encoding="utf-8")
            fm_match = re.match(r'^---\r?\n(.*?)\r?\n(---\r?\n.*)\Z', content, flags=re.DOTALL)
            if not fm_match:
                logging.warning("Frontmatter YAML no encontrado en %s; omitiendo actualización.", dataset_md)
            else:
                fm_text = fm_match.group(1)
                rest_text = fm_match.group(2)
                updated_fm = _update_odkn_frontmatter_text(fm_text, start_iso, end_iso, integrity_map)
                new_content = f"---\n{updated_fm}\n{rest_text}"
                with open(dataset_md, "w", encoding="utf-8", newline="\n") as f:
                    f.write(new_content)
                logging.info(
                    "Metadatos ODKN actualizados en %s (cobertura: %s a %s, activos verificados: %d)",
                    dataset_md.relative_to(repo_dir),
                    start_iso,
                    end_iso,
                    len(integrity_map),
                )
        except Exception as e:
            logging.warning("No se pudo actualizar metadatos ODKN en %s: %s", dataset_md, e)
    else:
        logging.warning("Concepto Dataset no encontrado en %s; omitiendo actualización.", dataset_md)

    # Actualizar perfil de deriva en .odkn/drift/ si la CLI `odkn` está disponible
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
                logging.info("Perfil de deriva ODKN actualizado en .odkn/drift/: %s", result.stdout.strip())
            else:
                logging.warning(
                    "odkn profile finalizó con código %d: %s",
                    result.returncode,
                    (result.stderr or result.stdout).strip(),
                )
        except Exception as e:
            logging.warning("No se pudo ejecutar 'odkn profile': %s", e)
    else:
        logging.info("CLI 'odkn' no instalada en PATH; omitiendo actualización de .odkn/drift/.")


# Alias de compatibilidad retroactiva
sync_okf_metadata = sync_odkn_metadata


def save_dataset(
    df: pd.DataFrame,
    output_dir: Path,
    base_name: str,
    output_formats: list[str]
) -> list[Path]:
    """Guarda el DataFrame en disco en los formatos solicitados (CSV, Parquet)."""
    saved_paths: list[Path] = []
    if df.empty:
        return saved_paths

    output_dir.mkdir(parents=True, exist_ok=True)

    for fmt in output_formats:
        fmt = fmt.strip().lower()
        filepath = output_dir / f"{base_name}.{fmt}"

        if fmt == 'csv':
            df.to_csv(filepath, index=False, encoding='utf-8')
        elif fmt == 'parquet':
            df.columns = df.columns.astype(str)
            df.to_parquet(filepath, index=False)
        logging.info("Guardado exitoso: %s (%d filas)", filepath, len(df))
        saved_paths.append(filepath)

    return saved_paths


def run_pipeline(
    mode: str = "incremental",
    max_pages: int = 0,
    output_dir: Path = REPO_ROOT / "data",
    base_name: str = "sismology",
    output_formats: list[str] | None = None,
    workers: int = 6,
    update_metadata: bool = True
) -> pd.DataFrame:
    """Ejecuta el pipeline completo de extracción soberana e integración ODKN v0.4."""
    if output_formats is None:
        output_formats = ["csv"]

    csv_path = output_dir / f"{base_name}.csv"
    if not csv_path.exists() and (REPO_ROOT / f"{base_name}.csv").exists():
        csv_path = REPO_ROOT / f"{base_name}.csv"

    existing_df = pd.DataFrame(columns=TARGET_COLUMNS)
    known_links: set[str] = set()

    if mode == "incremental" and csv_path.exists():
        try:
            existing_df = pd.read_csv(csv_path, dtype={'profundidad': float, 'magnitud': float})
            known_links = set(existing_df['enlace_detalle'].dropna().unique())
            logging.info("Modo incremental: %d registros previos cargados desde %s", len(existing_df), csv_path.name)
        except Exception as e:
            logging.warning("Error leyendo dataset existente %s, procediendo con refresh: %s", csv_path, e)

    new_dataframes: list[pd.DataFrame] = []
    page_num = 1
    consecutive_known_pages = 0
    pbar = tqdm(desc="Extrayendo páginas OSC")

    while True:
        data, url, status_code = fetch_page_data(page_num)

        if data is None or not data:
            logging.info("Fin de listado o error en página %d.", page_num)
            break

        # En modo incremental, filtrar solo enlaces no registrados
        data_to_enrich: list[dict[str, Any]] = []
        if mode == "incremental" and known_links:
            unseen_data = [row for row in data if row.get('enlace_detalle') not in known_links]
            if len(unseen_data) == 0:
                consecutive_known_pages += 1
                logging.info("Página %d con todos los registros ya conocidos (%d/2)", page_num, consecutive_known_pages)
                if consecutive_known_pages >= 2:
                    logging.info("Corte anticipado: registros actualizados hasta la última fecha disponible.")
                    break
            else:
                consecutive_known_pages = 0
                data_to_enrich = unseen_data
        else:
            data_to_enrich = data

        if data_to_enrich:
            data_enriched = enrich_with_details(data_to_enrich, max_workers=workers)
            df_page = transform_dataset(data_enriched, url, status_code)
            if not df_page.empty:
                new_dataframes.append(df_page)

        pbar.update(1)
        pbar.set_postfix({"pág": page_num, "nuevos": sum(len(df) for df in new_dataframes)})

        if max_pages > 0 and page_num >= max_pages:
            logging.info("Límite alcanzado de %d páginas solicitadas.", max_pages)
            break
        page_num += 1

    pbar.close()

    # Combinar registros nuevos con existentes
    if new_dataframes:
        new_df = pd.concat(new_dataframes, ignore_index=True)
        logging.info("Total nuevos registros extraídos: %d", len(new_df))
        if not existing_df.empty:
            final_df = pd.concat([new_df, existing_df], ignore_index=True)
        else:
            final_df = new_df

        # Deduplicar por enlace de detalle o tríada espacio-temporal
        final_df = final_df.drop_duplicates(subset=['enlace_detalle'], keep='first')
        if 'fecha_hora_registro' in final_df.columns:
            final_df = final_df.sort_values(by='fecha_hora_registro', ascending=False)

        save_dataset(final_df, output_dir, base_name, output_formats)

        if update_metadata:
            sync_odkn_metadata(final_df, REPO_ROOT)
    elif mode == "full-refresh" and not existing_df.empty:
        final_df = existing_df
        save_dataset(final_df, output_dir, base_name, output_formats)
        if update_metadata:
            sync_odkn_metadata(final_df, REPO_ROOT)
    else:
        logging.info("Sin registros nuevos detectados. El catálogo ya se encuentra actualizado.")
        final_df = existing_df

    return final_df


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extractor soberano de sismología de Bolivia (Observatorio San Calixto) en formato ODKN v0.4."
    )
    parser.add_argument(
        "--mode",
        choices=["incremental", "full-refresh", "brute-force"],
        default="incremental",
        help="Modo de ejecución: 'incremental' (por defecto, detecta registros nuevos), 'full-refresh', o 'brute-force'"
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default=str(REPO_ROOT / "data"),
        help="Directorio de destino para los artefactos de datos (por defecto 'data/')."
    )
    parser.add_argument(
        "--base-name",
        type=str,
        default="sismology",
        help="Nombre base del archivo de salida (por defecto 'sismology')."
    )
    parser.add_argument(
        "--format",
        type=str,
        default="csv,parquet",
        help="Formatos de exportación separados por coma (ej. 'csv,parquet')."
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=0,
        help="Límite máximo de páginas a procesar (0 para sin límite)."
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=6,
        help="Número de hilos concurrentes para descarga de detalles."
    )
    parser.add_argument(
        "--no-metadata-update",
        action="store_true",
        help="Desactivar sincronización automática de datasets/sismologia_bolivia.md y .odkn/drift/"
    )

    args = parser.parse_args()
    output_dir = Path(args.data_dir).resolve()
    formats = [f.strip() for f in args.format.split(",") if f.strip()]

    logging.info("Ejecutando pipeline en %s (Modo: %s, Salida: %s)...", REPO_ROOT, args.mode, output_dir)

    run_pipeline(
        mode=args.mode,
        max_pages=args.max_pages,
        output_dir=output_dir,
        base_name=args.base_name,
        output_formats=formats,
        workers=args.workers,
        update_metadata=not args.no_metadata_update
    )


if __name__ == "__main__":
    main()
