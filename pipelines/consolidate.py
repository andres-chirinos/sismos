#!/usr/bin/env python3
"""Motor determinístico de consolidación, triangulación, deduplicación y atribución multiagencia
para el catálogo ODKN v0.4 `bundles/consolidado/` en el cuadrante cercano a Bolivia [-75, -28, -52, -5].
"""
from __future__ import annotations

import argparse
import datetime
import json
import logging
import math
import os
import statistics
import sys
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

_UNSET: Any = object()

from pipelines.odkn_bundle_builder import (
    BBOX_CUADRANTE_BOLIVIA,
    GENERATED_BY,
    sha256_file,
    write_json_lf,
    write_lf,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

MIN_LAT, MAX_LAT = -28.0, -5.0
MIN_LON, MAX_LON = -75.0, -52.0
BO_MIN_LAT, BO_MAX_LAT = -22.90, -9.67
BO_MIN_LON, BO_MAX_LON = -69.64, -57.45

# Parámetros normativos de triangulación
MAX_DELTA_SEC = 30.0
MAX_CLUSTER_SPAN_SEC = 45.0
MAX_DIST_KM = 75.0
MAX_DEPTH_DELTA_KM = 50.0
MAX_DEPTH_DELTA_FIXED_KM = 75.0
FIXED_DEFAULT_DEPTHS = {10.0, 12.0, 33.0}
MAX_MAG_DELTA = 1.0
MAX_MAG_DELTA_CROSS_SCALE = 1.3

# Jerarquía científica de preferencia (menor índice = mayor prioridad)
HYPO_PRIORITY = ["isc", "csn_cl", "osc", "usgs", "gfz", "emsc", "usp_br", "gcmt"]
MAG_PRIORITY = ["gcmt", "gfz", "usgs", "isc", "osc", "csn_cl", "emsc", "usp_br"]


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def _depth_cat_std(depth: float | None) -> str:
    if depth is None or math.isnan(depth):
        return "sin_dato_numerico"
    if depth < 70.0:
        return "superficial"
    if depth < 300.0:
        return "intermedio"
    return "profundo"


def _depth_cat_osc2026(depth: float | None) -> str:
    if depth is None or math.isnan(depth):
        return "sin_dato_numerico"
    if depth <= 75.0:
        return "superficial"
    if depth <= 350.0:
        return "intermedio"
    return "profundo"


def _load_osc_unified(bundle_root: Path | None = None) -> list[dict[str, Any]]:
    """Carga la unión del histórico congelado Joomla + catálogo activo WordPress de bundles/osc."""
    bundles_dir = Path(bundle_root) if bundle_root is not None else REPO_ROOT / "bundles"
    osc_dir = bundles_dir / "osc" / "data"
    hist_pq = osc_dir / "sismology_historica.parquet"
    act_pq = osc_dir / "sismology.parquet"
    if not hist_pq.is_file() and not act_pq.is_file():
        return []

    hist_df = pd.read_parquet(hist_pq) if hist_pq.is_file() else pd.DataFrame()
    act_df = pd.read_parquet(act_pq) if act_pq.is_file() else pd.DataFrame()

    merged = pd.merge(
        hist_df,
        act_df,
        on="id_evento",
        how="outer",
        suffixes=("_h", "_a"),
    )

    records: list[dict[str, Any]] = []
    for row in merged.itertuples(index=False):
        id_ev = int(row.id_evento)
        utc_raw = getattr(row, "fecha_hora_utc", None)
        if pd.isna(utc_raw) or not str(utc_raw).strip():
            local_raw = getattr(row, "fecha_hora_registro_h", None) or getattr(row, "fecha_hora_registro_a", None)
            if pd.isna(local_raw) or not str(local_raw).strip():
                continue
            dt_local = datetime.datetime.strptime(str(local_raw).strip()[:19], "%Y-%m-%d %H:%M:%S")
            dt_utc = dt_local + datetime.timedelta(hours=4)
        else:
            dt_utc = datetime.datetime.strptime(str(utc_raw).strip()[:19], "%Y-%m-%d %H:%M:%S")

        if dt_utc.year < 2009:
            continue

        lat_h = getattr(row, "latitud_h", None)
        lat_a = getattr(row, "latitud_a", None)
        lon_h = getattr(row, "longitud_h", None)
        lon_a = getattr(row, "longitud_a", None)

        lat = (
            float(lat_h)
            if pd.notna(lat_h) and abs(float(lat_h) - round(float(lat_h), 2)) > 1e-6
            else (float(lat_a) if pd.notna(lat_a) else (float(lat_h) if pd.notna(lat_h) else None))
        )
        lon = (
            float(lon_h)
            if pd.notna(lon_h) and abs(float(lon_h) - round(float(lon_h), 2)) > 1e-6
            else (float(lon_a) if pd.notna(lon_a) else (float(lon_h) if pd.notna(lon_h) else None))
        )
        if lat is None or lon is None or not (MIN_LAT <= lat <= MAX_LAT and MIN_LON <= lon <= MAX_LON):
            continue

        prof_a = getattr(row, "profundidad_a", None)
        prof_h = getattr(row, "profundidad_h", None)
        prof = float(prof_a) if pd.notna(prof_a) else (float(prof_h) if pd.notna(prof_h) else None)

        mag_a = getattr(row, "magnitud_a", None)
        mag_h = getattr(row, "magnitud_h", None)
        mag = float(mag_a) if pd.notna(mag_a) else (float(mag_h) if pd.notna(mag_h) else None)

        reg_a = getattr(row, "region_base_a", None)
        reg_h = getattr(row, "region_base_h", None)
        region = str(reg_a).strip() if pd.notna(reg_a) and str(reg_a).strip() else (str(reg_h).strip() if pd.notna(reg_h) else "")

        intens = getattr(row, "intensidad_mm", None)
        intens_str = str(intens).strip() if pd.notna(intens) and str(intens).strip() else ""

        url_a = getattr(row, "enlace_detalle_a", None)
        url_h = getattr(row, "enlace_detalle_h", None)
        url = str(url_a).strip() if pd.notna(url_a) and str(url_a).strip() else (str(url_h).strip() if pd.notna(url_h) else f"https://osc.org.bo/detalle-sismo/?ID={id_ev}")

        records.append(
            {
                "bundle_origen": "bundles/osc",
                "agencia_codigo": "osc",
                "evento_id_agencia": str(id_ev),
                "fecha_hora_utc": dt_utc.strftime("%Y-%m-%d %H:%M:%S"),
                "epoch": dt_utc.replace(tzinfo=datetime.timezone.utc).timestamp(),
                "latitud": lat,
                "longitud": lon,
                "profundidad_km": prof,
                "magnitud": mag,
                "tipo_magnitud": "ML",
                "autor_solucion": "OSC",
                "contribuyente_original": "OSC",
                "region_texto": region,
                "url_evento": url,
                "licencia_origen": "CC-BY-4.0",
                "atribucion_texto": "Observatorio San Calixto (OSC, Bolivia), https://osc.org.bo/",
                "intensidad_mm": intens_str,
                "strike_1": None,
                "dip_1": None,
                "rake_1": None,
                "mw_gcmt": None,
            }
        )
    logging.info("[consolidate] Cargados %d eventos de bundles/osc (en cuadrante Bolivia)", len(records))
    return records


def _load_open_source_bundle(
    slug: str,
    resource_name: str,
    bundle_root: Path | None = None,
) -> list[dict[str, Any]]:
    bundles_dir = Path(bundle_root) if bundle_root is not None else REPO_ROOT / "bundles"
    pq_path = bundles_dir / slug / "data" / f"{resource_name}.parquet"
    if not pq_path.is_file():
        logging.warning("[consolidate] Bundle %s no encontrado en %s; omitiendo.", slug, pq_path)
        return []
    df = pd.read_parquet(pq_path)
    records: list[dict[str, Any]] = []
    has_gcmt = slug == "gcmt" and "strike_1" in df.columns
    for row in df.itertuples(index=False):
        utc_s = str(row.fecha_hora_utc).strip()[:19]
        try:
            dt_utc = datetime.datetime.strptime(utc_s, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
        if dt_utc.year < 2009:
            continue
        lat = float(row.latitud)
        lon = float(row.longitud)
        if not (MIN_LAT <= lat <= MAX_LAT and MIN_LON <= lon <= MAX_LON):
            continue
        prof = float(row.profundidad_km) if pd.notna(row.profundidad_km) else None
        mag = float(row.magnitud) if pd.notna(row.magnitud) else None

        records.append(
            {
                "bundle_origen": f"bundles/{slug}",
                "agencia_codigo": str(row.agencia_codigo),
                "evento_id_agencia": str(row.evento_id_agencia),
                "fecha_hora_utc": utc_s,
                "epoch": dt_utc.replace(tzinfo=datetime.timezone.utc).timestamp(),
                "latitud": lat,
                "longitud": lon,
                "profundidad_km": prof,
                "magnitud": mag,
                "tipo_magnitud": str(row.tipo_magnitud).strip() if pd.notna(row.tipo_magnitud) else "",
                "autor_solucion": str(row.autor_solucion).strip() if pd.notna(row.autor_solucion) else "",
                "contribuyente_original": str(row.contribuyente_original).strip() if pd.notna(row.contribuyente_original) else "",
                "region_texto": str(row.region_texto).strip() if pd.notna(row.region_texto) else "",
                "url_evento": str(row.url_evento).strip(),
                "licencia_origen": str(row.licencia_origen).strip(),
                "atribucion_texto": str(row.atribucion_texto).strip(),
                "intensidad_mm": "",
                "strike_1": int(row.strike_1) if has_gcmt and pd.notna(row.strike_1) else None,
                "dip_1": int(row.dip_1) if has_gcmt and pd.notna(row.dip_1) else None,
                "rake_1": int(row.rake_1) if has_gcmt and pd.notna(row.rake_1) else None,
                "mw_gcmt": mag if has_gcmt else None,
            }
        )
    logging.info("[consolidate] Cargados %d eventos de bundles/%s", len(records), slug)
    return records


def _cluster_events(records: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    """Asocia soluciones multiagencia del mismo evento físico mediante barrido temporal + Union-Find."""
    records.sort(key=lambda r: (r["epoch"], r["agencia_codigo"], r["evento_id_agencia"]))
    n = len(records)
    parent = list(range(n))
    comp_members: dict[int, list[int]] = {i: [i] for i in range(n)}
    comp_agencies: dict[int, set[str]] = {i: {records[i]["agencia_codigo"]} for i in range(n)}
    comp_tmin: dict[int, float] = {i: records[i]["epoch"] for i in range(n)}
    comp_tmax: dict[int, float] = {i: records[i]["epoch"] for i in range(n)}

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def can_merge_pair(a: dict[str, Any], b: dict[str, Any]) -> bool:
        dt = abs(a["epoch"] - b["epoch"])
        if dt > MAX_DELTA_SEC:
            return False
        same_agency = a["agencia_codigo"] == b["agencia_codigo"]
        if same_agency:
            # Solo colapsar duplicados físicos exactos conocidos dentro del catálogo OSC
            if a["agencia_codigo"] != "osc":
                return False
            if dt > 2.0:
                return False
            if abs(a["latitud"] - b["latitud"]) > 0.1 or abs(a["longitud"] - b["longitud"]) > 0.1:
                return False
            if _haversine_km(a["latitud"], a["longitud"], b["latitud"], b["longitud"]) > 10.0:
                return False
            if a["magnitud"] is not None and b["magnitud"] is not None and abs(a["magnitud"] - b["magnitud"]) > 0.5:
                return False
            return True

        # Prefiltro angular rápido (~75 km)
        if abs(a["latitud"] - b["latitud"]) > 0.85 or abs(a["longitud"] - b["longitud"]) > 0.95:
            return False

        dist = _haversine_km(a["latitud"], a["longitud"], b["latitud"], b["longitud"])
        if dist > MAX_DIST_KM:
            return False

        da, db = a["profundidad_km"], b["profundidad_km"]
        if da is not None and db is not None:
            tol_d = MAX_DEPTH_DELTA_FIXED_KM if (da in FIXED_DEFAULT_DEPTHS or db in FIXED_DEFAULT_DEPTHS) else MAX_DEPTH_DELTA_KM
            if abs(da - db) > tol_d:
                return False

        ma, mb = a["magnitud"], b["magnitud"]
        if ma is not None and mb is not None:
            cross_scale = (a["agencia_codigo"] in ("gcmt", "csn_cl") or b["agencia_codigo"] in ("gcmt", "csn_cl"))
            tol_m = MAX_MAG_DELTA_CROSS_SCALE if cross_scale else MAX_MAG_DELTA
            if abs(ma - mb) > tol_m:
                return False

        return True

    for i in range(n):
        ri = records[i]
        ti = ri["epoch"]
        j = i - 1
        while j >= 0 and (ti - records[j]["epoch"]) <= MAX_DELTA_SEC:
            rj = records[j]
            if can_merge_pair(ri, rj):
                ra, rb = find(i), find(j)
                if ra != rb:
                    # Evitar encadenamiento temporal excesivo y colisiones de misma agencia no-OSC
                    new_tmin = min(comp_tmin[ra], comp_tmin[rb])
                    new_tmax = max(comp_tmax[ra], comp_tmax[rb])
                    overlap_agencies = (comp_agencies[ra] & comp_agencies[rb]) - {"osc"}
                    if (new_tmax - new_tmin) <= MAX_CLUSTER_SPAN_SEC and not overlap_agencies:
                        if len(comp_members[ra]) < len(comp_members[rb]):
                            ra, rb = rb, ra
                        parent[rb] = ra
                        comp_members[ra].extend(comp_members.pop(rb))
                        comp_agencies[ra] |= comp_agencies.pop(rb)
                        comp_tmin[ra] = new_tmin
                        comp_tmax[ra] = new_tmax
                        comp_tmin.pop(rb, None)
                        comp_tmax.pop(rb, None)
            j -= 1

    clusters = [[records[idx] for idx in idxs] for idxs in comp_members.values()]
    return clusters


def _consolidate_schemas() -> tuple[dict[str, Any], dict[str, Any]]:
    consolidated_schema = {
        "$schema": "https://specs.frictionlessdata.io/schemas/table-schema.json",
        "fields": [
            {"name": "evento_consolidado_id", "type": "string", "description": "Identificador determinístico único del evento sísmico físico consolidado.", "constraints": {"required": True, "unique": True}},
            {"name": "fecha_hora_utc", "type": "datetime", "format": "%Y-%m-%d %H:%M:%S", "description": "Fecha y hora de origen UTC de la solución hipocentral preferida (único campo datetime del esquema).", "constraints": {"required": True}},
            {"name": "fecha_hora_bolivia", "type": "string", "description": "Fecha y hora local de Bolivia (America/La_Paz, UTC-4) en formato YYYY-MM-DD HH:MM:SS.", "constraints": {"required": True}},
            {"name": "en_bolivia_bbox", "type": "boolean", "description": "Indica si el epicentro preferido cae dentro del recuadro nacional de Bolivia [-69.64, -22.90, -57.45, -9.67].", "constraints": {"required": True}},
            {"name": "region_referencia", "type": "string", "description": "Descripción geográfica preferida del epicentro (priorizando denominación local OSC cuando existe).", "constraints": {"required": False}},
            {"name": "latitud_preferida", "type": "number", "description": "Latitud WGS84 de la solución hipocentral preferida según jerarquía científica.", "constraints": {"required": True, "minimum": -28.0, "maximum": -5.0}},
            {"name": "longitud_preferida", "type": "number", "description": "Longitud WGS84 de la solución hipocentral preferida según jerarquía científica.", "constraints": {"required": True, "minimum": -75.0, "maximum": -52.0}},
            {"name": "profundidad_preferida_km", "type": "number", "description": "Profundidad focal (km) de la solución preferida.", "constraints": {"required": False, "minimum": -10, "maximum": 800}},
            {"name": "agencia_hipocentro_preferida", "type": "string", "description": "Código de la agencia seleccionada como referencia hipocentral.", "constraints": {"required": True}},
            {"name": "magnitud_preferida", "type": "number", "description": "Magnitud de la solución preferida (priorizando Mw de Global CMT/GFZ/USGS cuando existe).", "constraints": {"required": False, "minimum": -2, "maximum": 10}},
            {"name": "tipo_magnitud_preferida", "type": "string", "description": "Escala de la magnitud preferida (Mw, mb, ML, etc.).", "constraints": {"required": False}},
            {"name": "agencia_magnitud_preferida", "type": "string", "description": "Código de la agencia seleccionada para la magnitud preferida.", "constraints": {"required": False}},
            {"name": "latitud_consenso", "type": "number", "description": "Promedio aritmético multiagencia de latitud WGS84.", "constraints": {"required": True, "minimum": -28.0, "maximum": -5.0}},
            {"name": "longitud_consenso", "type": "number", "description": "Promedio aritmético multiagencia de longitud WGS84.", "constraints": {"required": True, "minimum": -75.0, "maximum": -52.0}},
            {"name": "profundidad_consenso_km", "type": "number", "description": "Promedio aritmético multiagencia de profundidad focal (km).", "constraints": {"required": False, "minimum": -10, "maximum": 800}},
            {"name": "magnitud_consenso", "type": "number", "description": "Promedio aritmético multiagencia de magnitud reportada.", "constraints": {"required": False, "minimum": -2, "maximum": 10}},
            {"name": "std_latitud", "type": "number", "description": "Desviación estándar poblacional de latitud entre agencias (grados; nula si solo 1 registro).", "constraints": {"required": False, "minimum": 0}},
            {"name": "std_longitud", "type": "number", "description": "Desviación estándar poblacional de longitud entre agencias (grados).", "constraints": {"required": False, "minimum": 0}},
            {"name": "std_profundidad_km", "type": "number", "description": "Desviación estándar poblacional de profundidad entre agencias (km).", "constraints": {"required": False, "minimum": 0}},
            {"name": "std_magnitud", "type": "number", "description": "Desviación estándar poblacional de magnitud entre agencias.", "constraints": {"required": False, "minimum": 0}},
            {"name": "max_distancia_epicentral_km", "type": "number", "description": "Distancia Haversine máxima (km) entre el epicentro consenso y la solución más alejada del clúster.", "constraints": {"required": False, "minimum": 0}},
            {"name": "categoria_profundidad_estandar", "type": "string", "description": "Categoría estándar (<70 superficial, 70–<300 intermedio, >=300 profundo, o sin_dato_numerico).", "constraints": {"required": True, "enum": ["superficial", "intermedio", "profundo", "sin_dato_numerico"]}},
            {"name": "categoria_profundidad_osc_2026", "type": "string", "description": "Categoría leyenda OSC 2026 (<=75 superficial, 75–350 intermedio, >350 profundo, o sin_dato_numerico).", "constraints": {"required": True, "enum": ["superficial", "intermedio", "profundo", "sin_dato_numerico"]}},
            {"name": "mw_gcmt", "type": "number", "description": "Magnitud de momento Mw del Global CMT Project cuando el evento cuenta con tensor de momento.", "constraints": {"required": False, "minimum": 0, "maximum": 10}},
            {"name": "strike_1", "type": "integer", "description": "Rumbo (strike) del primer plano nodal (Global CMT, 0–360°).", "constraints": {"required": False, "minimum": 0, "maximum": 360}},
            {"name": "dip_1", "type": "integer", "description": "Buzamiento (dip) del primer plano nodal (Global CMT, 0–90°).", "constraints": {"required": False, "minimum": 0, "maximum": 90}},
            {"name": "rake_1", "type": "integer", "description": "Deslizamiento (rake) del primer plano nodal (Global CMT, -180 a 180°).", "constraints": {"required": False, "minimum": -180, "maximum": 180}},
            {"name": "intensidad_mm_osc", "type": "string", "description": "Intensidad Mercalli Modificada reportada por el OSC cuando el evento cuenta con registro boliviano.", "constraints": {"required": False}},
            {"name": "n_fuentes", "type": "integer", "description": "Número de agencias/bundles distintos que confirman el evento físico.", "constraints": {"required": True, "minimum": 1}},
            {"name": "n_registros_origen", "type": "integer", "description": "Número total de registros fuente agrupados (incluye eventuales duplicados internos OSC).", "constraints": {"required": True, "minimum": 1}},
            {"name": "fuentes_lista", "type": "string", "description": "Lista ordenada separada por coma de los códigos de agencia concordantes (ej. emsc,gfz,osc,usgs).", "constraints": {"required": True}},
            {"name": "subagencias_contribuyentes", "type": "string", "description": "Subagencias regionales contribuyentes reportadas dentro de EMSC/ISC/etc. (ej. CSN, GUC, LIM, SJA).", "constraints": {"required": False}},
            {"name": "licencias_involucradas", "type": "string", "description": "Lista ordenada de licencias SPDX presentes entre las fuentes del evento.", "constraints": {"required": True}},
            {"name": "atribucion_fuentes", "type": "string", "description": "Trazabilidad compacta de agencias e identificadores fuente (AGENCIA:ID | ...); los textos institucionales y plantillas URL residen en classifications/agencias_atribucion.csv.", "constraints": {"required": True}},
        ],
        "primaryKey": ["evento_consolidado_id"],
        "missingValues": [""],
    }

    bridge_schema = {
        "$schema": "https://specs.frictionlessdata.io/schemas/table-schema.json",
        "fields": [
            {"name": "evento_consolidado_id", "type": "string", "description": "Clave foránea hacia sismos_consolidado.evento_consolidado_id.", "constraints": {"required": True}},
            {"name": "agencia_codigo", "type": "string", "description": "Código canónico de la agencia fuente (clave foránea hacia classifications/agencias_atribucion.csv).", "constraints": {"required": True}},
            {"name": "evento_id_agencia", "type": "string", "description": "Identificador nativo del evento en la agencia fuente.", "constraints": {"required": True}},
            {"name": "fecha_hora_utc", "type": "datetime", "format": "%Y-%m-%d %H:%M:%S", "description": "Fecha y hora UTC reportada originalmente por esta agencia.", "constraints": {"required": True}},
            {"name": "latitud", "type": "number", "description": "Latitud WGS84 original de esta agencia.", "constraints": {"required": True, "minimum": -28.0, "maximum": -5.0}},
            {"name": "longitud", "type": "number", "description": "Longitud WGS84 original de esta agencia.", "constraints": {"required": True, "minimum": -75.0, "maximum": -52.0}},
            {"name": "profundidad_km", "type": "number", "description": "Profundidad focal original de esta agencia (km).", "constraints": {"required": False, "minimum": -10, "maximum": 800}},
            {"name": "magnitud", "type": "number", "description": "Magnitud original de esta agencia.", "constraints": {"required": False, "minimum": -2, "maximum": 10}},
            {"name": "tipo_magnitud", "type": "string", "description": "Escala de magnitud original.", "constraints": {"required": False}},
            {"name": "autor_solucion", "type": "string", "description": "Autor o red de cálculo reportado por la fuente.", "constraints": {"required": False}},
            {"name": "contribuyente_original", "type": "string", "description": "Agencia contribuyente original reportada (ej. CSN, GUC, LIM, SJA).", "constraints": {"required": False}},
            {"name": "delta_segundos_consenso", "type": "number", "description": "Diferencia absoluta en segundos respecto a la hora UTC preferida del evento consolidado.", "constraints": {"required": True, "minimum": 0}},
            {"name": "distancia_consenso_km", "type": "number", "description": "Distancia Haversine (km) entre el epicentro de esta agencia y el epicentro consenso.", "constraints": {"required": True, "minimum": 0}},
            {"name": "es_hipocentro_preferido", "type": "boolean", "description": "Verdadero si esta solución fue seleccionada como hipocentro preferido del evento.", "constraints": {"required": True}},
            {"name": "es_magnitud_preferida", "type": "boolean", "description": "Verdadero si esta solución fue seleccionada como magnitud preferida del evento.", "constraints": {"required": True}},
            {"name": "licencia_origen", "type": "string", "description": "Licencia SPDX de la fuente original.", "constraints": {"required": True}},
        ],
        "primaryKey": ["evento_consolidado_id", "agencia_codigo", "evento_id_agencia"],
        "missingValues": [""],
    }
    return consolidated_schema, bridge_schema


def load_previous_consolidation_snapshot(
    bundle_dir: Path,
) -> tuple[int, int, dict[tuple[str, str], tuple[str, int, str]]]:
    """Carga el snapshot previo de `bundles/consolidado/data/*.parquet` antes de sobrescribirlo.

    Retorna `(prev_unique_events, prev_bridge_links, prev_links)` donde `prev_links` mapea
    `(agencia_codigo, evento_id_agencia) -> (prev_evento_consolidado_id, prev_n_fuentes, prev_agencia_magnitud_preferida)`.
    """
    data_dir = bundle_dir / "data"
    cons_pq = data_dir / "sismos_consolidado.parquet"
    bridge_pq = data_dir / "sismos_fuentes_enlace.parquet"

    prev_unique_events = 0
    prev_bridge_links = 0
    prev_cons_meta: dict[str, tuple[int, str]] = {}

    if cons_pq.is_file():
        prev_cons_df = pd.read_parquet(
            cons_pq,
            columns=["evento_consolidado_id", "n_fuentes", "agencia_magnitud_preferida"],
        )
        prev_unique_events = len(prev_cons_df)
        for ev_id, n_fuentes, ag_mag in zip(
            prev_cons_df["evento_consolidado_id"],
            prev_cons_df["n_fuentes"],
            prev_cons_df["agencia_magnitud_preferida"],
        ):
            mag_str = "" if pd.isna(ag_mag) else str(ag_mag).strip()
            prev_cons_meta[str(ev_id)] = (int(n_fuentes), mag_str)

    prev_links: dict[tuple[str, str], tuple[str, int, str]] = {}
    if bridge_pq.is_file():
        prev_bridge_df = pd.read_parquet(
            bridge_pq,
            columns=["evento_consolidado_id", "agencia_codigo", "evento_id_agencia"],
        )
        prev_bridge_links = len(prev_bridge_df)
        for ev_id, ag_code, ev_ag_id in zip(
            prev_bridge_df["evento_consolidado_id"],
            prev_bridge_df["agencia_codigo"],
            prev_bridge_df["evento_id_agencia"],
        ):
            cons_id = str(ev_id)
            n_fuentes, mag_str = prev_cons_meta.get(cons_id, (1, ""))
            prev_links[(str(ag_code), str(ev_ag_id))] = (cons_id, n_fuentes, mag_str)

    return prev_unique_events, prev_bridge_links, prev_links


def compute_retriangulation_metrics(
    prev_unique_events: int,
    prev_bridge_links: int,
    prev_links: dict[tuple[str, str], tuple[str, int, str]],
    cons_df: pd.DataFrame,
    bridge_df: pd.DataFrame,
    *,
    ran_at_utc: str,
) -> dict[str, Any]:
    """Calcula métricas exactas de difusión y re-triangulación respecto al catálogo previo."""
    new_unique_events = len(cons_df)
    new_bridge_links = len(bridge_df)

    added_counts: dict[str, int] = {}
    seen_new_pairs: set[tuple[str, str]] = set()
    event_pairs: dict[str, list[tuple[str, str]]] = {}

    if not bridge_df.empty:
        for ev_id, ag_code, ev_ag_id in zip(
            bridge_df["evento_consolidado_id"],
            bridge_df["agencia_codigo"],
            bridge_df["evento_id_agencia"],
        ):
            cons_id = str(ev_id)
            pair = (str(ag_code), str(ev_ag_id))
            event_pairs.setdefault(cons_id, []).append(pair)
            if pair not in seen_new_pairs:
                seen_new_pairs.add(pair)
                if pair not in prev_links:
                    added_counts[pair[0]] = added_counts.get(pair[0], 0) + 1

    per_agency_added_links = dict(sorted(added_counts.items()))

    mag_rank = {a: idx for idx, a in enumerate(MAG_PRIORITY)}
    events_gained_agencies = 0
    events_upgraded_magnitude = 0

    if not cons_df.empty and prev_links:
        for ev_id, n_fuentes, ag_mag in zip(
            cons_df["evento_consolidado_id"],
            cons_df["n_fuentes"],
            cons_df["agencia_magnitud_preferida"],
        ):
            cons_id = str(ev_id)
            existing_metas = [prev_links[pair] for pair in event_pairs.get(cons_id, ()) if pair in prev_links]
            if not existing_metas:
                continue

            new_n = int(n_fuentes)
            max_prev_n = max(meta[1] for meta in existing_metas)
            if new_n > max_prev_n:
                events_gained_agencies += 1

            new_mag_ag = "" if pd.isna(ag_mag) else str(ag_mag).strip()
            if new_mag_ag:
                prev_mag_agencies = {meta[2] for meta in existing_metas}
                if new_mag_ag not in prev_mag_agencies:
                    prev_nonempty = [a for a in prev_mag_agencies if a]
                    if not prev_nonempty or mag_rank.get(new_mag_ag, 99) <= min(
                        mag_rank.get(a, 99) for a in prev_nonempty
                    ):
                        events_upgraded_magnitude += 1

    return {
        "prev_unique_events": prev_unique_events,
        "new_unique_events": new_unique_events,
        "net_new_events": new_unique_events - prev_unique_events,
        "prev_bridge_links": prev_bridge_links,
        "new_bridge_links": new_bridge_links,
        "net_new_links": new_bridge_links - prev_bridge_links,
        "per_agency_added_links": per_agency_added_links,
        "events_gained_agencies": events_gained_agencies,
        "events_upgraded_magnitude": events_upgraded_magnitude,
        "ran_at_utc": ran_at_utc,
    }


def update_sync_status_consolidation(status_file: Path, metrics: dict[str, Any]) -> dict[str, Any]:
    """Fusiona de forma atómica el bloque `consolidation` dentro de `pipelines/sync_status.json`."""
    data: dict[str, Any]
    if status_file.is_file():
        try:
            loaded = json.loads(status_file.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                data = loaded
            else:
                logging.warning("[consolidate] %s no contiene un objeto JSON; reinicializando estructura mínima.", status_file)
                data = {}
        except (OSError, json.JSONDecodeError) as exc:
            logging.warning("[consolidate] No se pudo leer %s (%s); reinicializando estructura mínima.", status_file, exc)
            data = {}
    else:
        data = {}

    data.setdefault("schema_version", "1.0")
    data.setdefault("updated_at_utc", metrics["ran_at_utc"])
    data["consolidation"] = metrics

    payload = json.dumps(data, ensure_ascii=False, indent=2).replace("\r\n", "\n").replace("\r", "\n") + "\n"
    status_file.parent.mkdir(parents=True, exist_ok=True)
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
            fh.write(payload)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, status_file)
    except Exception:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise

    return data


def build_consolidated_bundle(
    cons_df: pd.DataFrame,
    bridge_df: pd.DataFrame,
    source_counts: dict[str, int],
    *,
    generated_at: str,
    log_date: str,
    bundle_root: Path | None = None,
    retriangulation_metrics: dict[str, Any] | None = None,
) -> None:
    bundles_dir = Path(bundle_root) if bundle_root is not None else REPO_ROOT / "bundles"
    bundle_dir = bundles_dir / "consolidado"
    data_dir = bundle_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    cons_csv = data_dir / "sismos_consolidado.csv"
    cons_pq = data_dir / "sismos_consolidado.parquet"
    bridge_csv = data_dir / "sismos_fuentes_enlace.csv"
    bridge_pq = data_dir / "sismos_fuentes_enlace.parquet"

    cons_df.to_csv(cons_csv, index=False, encoding="utf-8", lineterminator="\n")
    cons_df.to_parquet(cons_pq, index=False)
    bridge_df.to_csv(bridge_csv, index=False, encoding="utf-8", lineterminator="\n")
    bridge_df.to_parquet(bridge_pq, index=False)

    cons_schema, bridge_schema = _consolidate_schemas()
    cons_schema_path = data_dir / "sismos_consolidado.schema.json"
    bridge_schema_path = data_dir / "sismos_fuentes_enlace.schema.json"
    write_json_lf(cons_schema_path, cons_schema)
    write_json_lf(bridge_schema_path, bridge_schema)

    write_lf(bundle_dir / ".gitattributes", "* text=auto eol=lf")

    dp_yaml = "\n".join(
        [
            "name: sismos-consolidado",
            'title: "Sismología Consolidada Multiagencia — Cuadrante de Bolivia"',
            'description: "Catálogo maestro deduplicado y triangulado en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0] integrando OSC Bolivia, USGS, EMSC, GFZ GEOFON, USP/RSBR Brasil, ISC, Global CMT y CSN Chile con trazabilidad y atribución por evento."',
            "licenses:",
            "  - name: CC-BY-4.0",
            '    path: "https://creativecommons.org/licenses/by/4.0/"',
            "resources:",
            "  - name: sismos_consolidado",
            "    path: sismos_consolidado.csv",
            "    format: csv",
            "    mediatype: text/csv",
            "    encoding: utf-8",
            "    schema: sismos_consolidado.schema.json",
            "  - name: sismos_consolidado_parquet",
            "    path: sismos_consolidado.parquet",
            "    format: parquet",
            "    mediatype: application/vnd.apache.parquet",
            "    schema: sismos_consolidado.schema.json",
            "  - name: sismos_fuentes_enlace",
            "    path: sismos_fuentes_enlace.csv",
            "    format: csv",
            "    mediatype: text/csv",
            "    encoding: utf-8",
            "    schema: sismos_fuentes_enlace.schema.json",
            "  - name: sismos_fuentes_enlace_parquet",
            "    path: sismos_fuentes_enlace.parquet",
            "    format: parquet",
            "    mediatype: application/vnd.apache.parquet",
            "    schema: sismos_fuentes_enlace.schema.json",
        ]
    )
    write_lf(data_dir / "datapackage.yaml", dp_yaml)

    cons_csv_sha, cons_csv_sz = sha256_file(cons_csv)
    cons_pq_sha, cons_pq_sz = sha256_file(cons_pq)
    cons_sch_sha, _ = sha256_file(cons_schema_path)
    br_csv_sha, br_csv_sz = sha256_file(bridge_csv)
    br_pq_sha, br_pq_sz = sha256_file(bridge_pq)
    br_sch_sha, _ = sha256_file(bridge_schema_path)

    if cons_df.empty:
        t_start = generated_at
        t_end = generated_at
        n_multi = 0
        n_bol = 0
        n_gcmt = 0
    else:
        t_start = str(cons_df["fecha_hora_utc"].min()).replace(" ", "T") + "Z"
        t_end = str(cons_df["fecha_hora_utc"].max()).replace(" ", "T") + "Z"
        n_multi = int((cons_df["n_fuentes"] >= 2).sum())
        n_bol = int(cons_df["en_bolivia_bbox"].sum())
        n_gcmt = int(cons_df["mw_gcmt"].notna().sum())

    # index.md
    write_lf(
        bundle_dir / "index.md",
        "\n".join(
            [
                "---",
                'okf_version: "0.3"',
                'title: "Sismología Consolidada Multiagencia — Cuadrante de Bolivia"',
                'description: "Bundle maestro ODKN v0.4 que consolida, triangula y deduplica eventos sísmicos en el cuadrante [-75.0, -28.0, -52.0, -5.0] a partir de 8 bundles fuente (OSC, USGS, EMSC, GFZ, USP-BR, ISC, Global CMT y CSN Chile) con atribución explícita por evento."',
                'license: "CC-BY-4.0"',
                "x-odkn:",
                "  base_uri: https://github.com/andres-chirinos/sismos/bundles/consolidado/",
                '  tlp_ceiling: "TLP:CLEAR"',
                "  prefixes:",
                "    dct: http://purl.org/dc/terms/",
                "    dcat: http://www.w3.org/ns/dcat#",
                "    skos: http://www.w3.org/2004/02/skos/core#",
                "    wikidata: https://www.wikidata.org/wiki/",
                "  type_map:",
                "    Classification: data",
                "    Crosswalk: data",
                "---",
                "",
                "# Sismología Consolidada Multiagencia — Cuadrante de Bolivia",
                "",
                f"Catálogo maestro consolidado de **`{len(cons_df):,}` eventos sísmicos físicos únicos** (de `{len(bridge_df):,}` registros fuente en `8` agencias, con `{n_multi:,}` eventos triangulados por `>= 2` fuentes, `{n_bol:,}` dentro del bounding box nacional de Bolivia y `{n_gcmt:,}` enriquecidos con tensor de momento `Mw` de Global CMT).",
                "",
                "## Datasets",
                "",
                f"* [Catálogo Sísmico Consolidado Multiagencia](datasets/sismos_consolidado.md) - Tabla maestra deduplicada (`{len(cons_df):,}` eventos físicos, consenso, dispersión epistémica y atribución).",
                f"* [Tabla Puente de Enlace y Atribución por Fuente](datasets/sismos_fuentes_enlace.md) - Trazabilidad 1:N (`{len(bridge_df):,}` registros) entre cada evento consolidado y cada agencia contribuyente.",
                "",
                "## Clasificaciones",
                "",
                "* [Agencias Sísmicas y Atribución Institucional](classifications/agencias_atribucion.md) - Catálogo controlado de los `8` bundles fuente con licencia SPDX, plantilla de enlace oficial y texto de atribución obligatorio.",
                "",
                "## Variables",
                "",
                "* [Índice de Variables y Schema Index](variables/index.md) - Definiciones semánticas Contract-First DRY.",
                "",
                "## Computaciones",
                "",
                "* [Resumen de Triangulación y Cobertura Multiagencia](computations/resumen_triangulacion_consolidada.md) - Consulta DuckDB reproducible de métricas de concordancia, dispersión y aporte por agencia.",
                "",
                "## Reglas",
                "",
                "* [Metodología de Consolidación, Deduplicación y Atribución Multiagencia](rules/metodologia_consolidacion_y_atribucion.md) - Tolerancias espacio-temporales, jerarquía científica y preservación de licencias.",
                "",
                "## Registro de Curación",
                "",
                "* [Registro de Curación](log.md) - Bitácora cronológica de consolidación.",
            ]
        ),
    )

    # classifications/agencias_atribucion (3NF institutional attribution table)
    cls_dir = bundle_dir / "classifications"
    cls_dir.mkdir(parents=True, exist_ok=True)
    agencies_rows = [
        {"agencia_codigo": "osc", "nombre_institucional": "Observatorio San Calixto (OSC, Bolivia)", "bundle_origen": "bundles/osc", "pais_o_region": "BO", "licencia_spdx": "CC-BY-4.0", "estado_extraccion": "suspended_automation", "url_portal": "https://osc.org.bo/", "url_evento_plantilla": "https://osc.org.bo/detalle-sismo/?ID={evento_id_agencia}", "atribucion_oficial": "Observatorio San Calixto (OSC, Bolivia), https://osc.org.bo/ (automatización suspendida desde 2026-12-24 por ToS §3/§5)"},
        {"agencia_codigo": "usgs", "nombre_institucional": "U.S. Geological Survey (USGS) — ComCat", "bundle_origen": "bundles/usgs", "pais_o_region": "US/Global", "licencia_spdx": "CC0-1.0", "estado_extraccion": "active", "url_portal": "https://earthquake.usgs.gov/fdsnws/event/1/", "url_evento_plantilla": "https://earthquake.usgs.gov/earthquakes/eventpage/{evento_id_agencia}/executive", "atribucion_oficial": "U.S. Geological Survey (USGS) Earthquake Hazards Program — ComCat (Dominio Público, CC0-1.0)"},
        {"agencia_codigo": "emsc", "nombre_institucional": "European-Mediterranean Seismological Centre (EMSC/CSEM)", "bundle_origen": "bundles/emsc", "pais_o_region": "EU/Global", "licencia_spdx": "CC-BY-4.0", "estado_extraccion": "active", "url_portal": "https://www.seismicportal.eu/fdsn-wsevent.html", "url_evento_plantilla": "https://www.seismicportal.eu/fdsnws/event/1/query?eventid={evento_id_agencia}", "atribucion_oficial": "European-Mediterranean Seismological Centre (EMSC/CSEM) SeismicPortal FDSNWS (CC-BY-4.0), con aportes regionales CSN, IGP, INPRES"},
        {"agencia_codigo": "gfz", "nombre_institucional": "GFZ German Research Centre for Geosciences (GEOFON + IPOC CX)", "bundle_origen": "bundles/gfz", "pais_o_region": "DE/Andes", "licencia_spdx": "CC-BY-4.0", "estado_extraccion": "active", "url_portal": "https://geofon.gfz.de/fdsnws/event/1/", "url_evento_plantilla": "https://geofon.gfz.de/eqinfo/event.php?id={evento_id_agencia}", "atribucion_oficial": "GFZ German Research Centre for Geosciences — GEOFON Program & IPOC CX Network (CC-BY-4.0)"},
        {"agencia_codigo": "usp_br", "nombre_institucional": "Centro de Sismologia da USP / RSBR (Brasil)", "bundle_origen": "bundles/usp_br", "pais_o_region": "BR", "licencia_spdx": "CC-BY-4.0", "estado_extraccion": "active", "url_portal": "https://moho.iag.usp.br/fdsnws/event/1/", "url_evento_plantilla": "https://moho.iag.usp.br/eq/event/{evento_id_agencia}", "atribucion_oficial": "Centro de Sismologia, IAG/USP — Rede Sismográfica Brasileira (RSBR), https://moho.iag.usp.br/"},
        {"agencia_codigo": "isc", "nombre_institucional": "International Seismological Centre (ISC)", "bundle_origen": "bundles/isc", "pais_o_region": "GB/Global", "licencia_spdx": "CC-BY-4.0", "estado_extraccion": "active", "url_portal": "https://www.isc.ac.uk/iscbulletin/", "url_evento_plantilla": "https://www.isc.ac.uk/cgi-bin/web-db-run?event_id={evento_id_agencia}&out_format=ISF2&request=COMPREHENSIVE", "atribucion_oficial": "International Seismological Centre (ISC), On-line Bulletin, https://doi.org/10.31905/D808B830 (integrando GUC, LIM, SJA, USP, OSC)"},
        {"agencia_codigo": "gcmt", "nombre_institucional": "Global Centroid-Moment-Tensor (GCMT) Project", "bundle_origen": "bundles/gcmt", "pais_o_region": "US/Global", "licencia_spdx": "CC-BY-4.0", "estado_extraccion": "active", "url_portal": "https://www.globalcmt.org/CMTfiles.html", "url_evento_plantilla": "https://www.globalcmt.org/CMTsearch.html", "atribucion_oficial": "Global Centroid-Moment-Tensor (GCMT) Project — Ekström, Nettles & Dziewoński (2012), PEPI 200-201:1-9"},
        {"agencia_codigo": "csn_cl", "nombre_institucional": "Centro Sismológico Nacional (CSN, Universidad de Chile) — Relocalizado Zenodo 13146436", "bundle_origen": "bundles/csn_cl", "pais_o_region": "CL", "licencia_spdx": "CC-BY-4.0", "estado_extraccion": "frozen_snapshot", "url_portal": "https://zenodo.org/records/13146436", "url_evento_plantilla": "https://zenodo.org/records/13146436", "atribucion_oficial": "Centro Sismológico Nacional (CSN, Universidad de Chile) — Catálogo Sísmico Relocalizado 1982–2020 (Zenodo 13146436, CC-BY-4.0)"},
    ]
    cls_csv = cls_dir / "agencias_atribucion.csv"
    pd.DataFrame(agencies_rows).to_csv(cls_csv, index=False, encoding="utf-8", lineterminator="\n")
    cls_schema_path = cls_dir / "agencias_atribucion.schema.json"
    write_json_lf(
        cls_schema_path,
        {
            "$schema": "https://specs.frictionlessdata.io/schemas/table-schema.json",
            "fields": [
                {"name": "agencia_codigo", "type": "string", "description": "Código canónico de la agencia/bundle fuente.", "constraints": {"required": True, "unique": True}},
                {"name": "nombre_institucional", "type": "string", "description": "Nombre oficial de la institución u observatorio.", "constraints": {"required": True}},
                {"name": "bundle_origen", "type": "string", "description": "Subcarpeta del bundle ODKN independiente dentro de andres-chirinos/sismos.", "constraints": {"required": True}},
                {"name": "pais_o_region", "type": "string", "description": "Código ISO de país o ámbito regional/global.", "constraints": {"required": True}},
                {"name": "licencia_spdx", "type": "string", "description": "Identificador SPDX de licencia de los datos de origen.", "constraints": {"required": True}},
                {"name": "estado_extraccion", "type": "string", "description": "Estado operativo de actualización (active, frozen_snapshot o suspended_automation).", "constraints": {"required": True, "enum": ["active", "frozen_snapshot", "suspended_automation"]}},
                {"name": "url_portal", "type": "string", "format": "uri", "description": "URL oficial del portal o servicio FDSNWS.", "constraints": {"required": True}},
                {"name": "url_evento_plantilla", "type": "string", "description": "Plantilla URI para reconstruir el enlace oficial de cada evento a partir de evento_id_agencia.", "constraints": {"required": True}},
                {"name": "atribucion_oficial", "type": "string", "description": "Cadena completa de atribución institucional y cita científica obligatoria.", "constraints": {"required": True}},
            ],
            "primaryKey": ["agencia_codigo"],
            "missingValues": [""],
        },
    )
    cls_csv_sha, cls_csv_sz = sha256_file(cls_csv)
    cls_sch_sha, _ = sha256_file(cls_schema_path)
    write_lf(
        cls_dir / "index.md",
        "\n".join(
            [
                "# Clasificaciones",
                "",
                "* [Agencias Sísmicas y Atribución Institucional](agencias_atribucion.md) - Catálogo maestro de los `8` bundles fuente, licencias SPDX, plantillas URL y citas institucionales.",
            ]
        ),
    )
    write_lf(
        cls_dir / "agencias_atribucion.md",
        "\n".join(
            [
                "---",
                "type: Classification",
                'title: "Agencias Sísmicas y Atribución Institucional"',
                'description: "Tabla controlada normalizada (3FN) que documenta los 8 bundles fuente que alimentan el catálogo consolidado, su licencia SPDX, estado de extracción, plantilla de enlace por evento y cita de atribución obligatoria."',
                'resource: "/classifications/agencias_atribucion.csv"',
                "tags:",
                "  - classification",
                "  - atribucion",
                "  - licencias",
                "  - agencias",
                '  - "TLP:CLEAR"',
                "sources:",
                "  - id: repo-bundles",
                '    resource: "https://github.com/andres-chirinos/sismos/blob/main/bundles.yaml"',
                '    title: "Registro Maestro de Bundles ODKN (bundles.yaml)"',
                "generated:",
                f"  by: {json.dumps(GENERATED_BY)}",
                f"  at: {json.dumps(generated_at)}",
                "x-odkn:",
                "  contracts:",
                "    - path: /classifications/agencias_atribucion.schema.json",
                f"      sha256: {cls_sch_sha}",
                "      standard: tableschema/2.0",
                "  distributions:",
                "    - path: /classifications/agencias_atribucion.csv",
                f"      sha256: {cls_csv_sha}",
                "      media_type: text/csv",
                "      format: csv",
                f"      byte_size: {cls_csv_sz}",
                "  relations:",
                "    - predicate: skos:related",
                "      path: /datasets/sismos_consolidado.md",
                "    - predicate: skos:related",
                "      path: /datasets/sismos_fuentes_enlace.md",
                "---",
                "",
                "# Agencias Sísmicas y Atribución Institucional",
                "",
                "Clasificación controlada en tercera forma normal (`8` agencias/bundles) que evita la repetición redundante de cadenas largas de atribución y plantillas URL en las `112k+` filas de [Tabla Puente de Enlace y Atribución por Fuente](../datasets/sismos_fuentes_enlace.md), preservando trazabilidad completa al unirse por `agencia_codigo`.[^repo-bundles]",
                "",
                "[^repo-bundles]: Registro maestro de bundles en `bundles.yaml` de `andres-chirinos/sismos`.",
            ]
        ),
    )

    # log.md
    counts_summary = ", ".join(f"`{k}={v:,}`" for k, v in source_counts.items())
    log_lines = [
        "# Registro de Curación",
        "",
        f"## {log_date}",
        "",
        f"- **Consolidación multiagencia (`{GENERATED_BY}`):** Generado `bundles/consolidado` desde `8` bundles fuente ({counts_summary}) -> **`{len(cons_df):,}` eventos físicos únicos** (`{len(bridge_df):,}` registros enlazados, `{n_multi:,}` triangulados por `>= 2` fuentes, `{n_gcmt:,}` con mecanismo focal `GCMT`, `{n_bol:,}` en el recuadro de Bolivia).",
    ]
    if retriangulation_metrics is not None:
        added_links = retriangulation_metrics.get("per_agency_added_links") or {}
        added_str = (
            ", ".join(f"`{ag}=+{cnt:,}`" for ag, cnt in added_links.items())
            if added_links
            else "sin enlaces nuevos"
        )
        log_lines.append(
            f"- **Re-triangulación incremental:** delta neto `{retriangulation_metrics['net_new_events']:+,}` eventos físicos (`{retriangulation_metrics['net_new_links']:+,}` enlaces), `{retriangulation_metrics['events_gained_agencies']:,}` eventos existentes enriquecidos con nuevas agencias, `{retriangulation_metrics['events_upgraded_magnitude']:,}` con magnitud preferida promovida (enlaces añadidos por agencia: {added_str})."
        )
    write_lf(bundle_dir / "log.md", "\n".join(log_lines))

    # datasets/index.md
    write_lf(
        bundle_dir / "datasets" / "index.md",
        "\n".join(
            [
                "# Datasets",
                "",
                f"* [Catálogo Sísmico Consolidado Multiagencia](sismos_consolidado.md) - `{len(cons_df):,}` eventos físicos deduplicados con consenso, dispersión y atribución.",
                f"* [Tabla Puente de Enlace y Atribución por Fuente](sismos_fuentes_enlace.md) - `{len(bridge_df):,}` registros fuente enlazados 1:N con URLs, licencias y distancias al consenso.",
            ]
        ),
    )

    # datasets/sismos_consolidado.md
    write_lf(
        bundle_dir / "datasets" / "sismos_consolidado.md",
        "\n".join(
            [
                "---",
                "type: Dataset",
                'title: "Catálogo Sísmico Consolidado Multiagencia — Cuadrante de Bolivia"',
                'description: "Tabla maestra deduplicada (1 fila por evento físico) obtenida mediante triangulación espacio-temporal de 8 bundles ODKN sísmicos (OSC, USGS, EMSC, GFZ, USP-BR, ISC, Global CMT y CSN Chile) con consenso, dispersión y atribución institucional."',
                'resource: "/data/sismos_consolidado.csv"',
                "tags:",
                "  - sismologia",
                "  - bolivia",
                "  - consolidado",
                "  - triangulacion",
                "  - multiagencia",
                '  - "TLP:CLEAR"',
                "sources:",
                "  - id: contrato-dp",
                '    resource: "/data/datapackage.yaml"',
                '    title: "Data Package del Catálogo Sísmico Consolidado"',
                "  - id: regla-consolidacion",
                '    resource: "/rules/metodologia_consolidacion_y_atribucion.md"',
                '    title: "Metodología de Consolidación, Deduplicación y Atribución Multiagencia"',
                "generated:",
                f"  by: {json.dumps(GENERATED_BY)}",
                f"  at: {json.dumps(generated_at)}",
                "x-odkn:",
                "  labels:",
                "    pref_label:",
                '      es: "Catálogo Sísmico Consolidado Multiagencia — Cuadrante de Bolivia"',
                '      en: "Consolidated Multi-Agency Seismic Catalog — Bolivia Quadrant"',
                "  coverage:",
                "    temporal:",
                f"      start: {json.dumps(t_start)}",
                f"      end: {json.dumps(t_end)}",
                '      accrual_periodicity: "PT12H"',
                f"    spatial_bbox: {json.dumps(BBOX_CUADRANTE_BOLIVIA)}",
                "  contracts:",
                "    - path: /data/sismos_consolidado.schema.json",
                f"      sha256: {cons_sch_sha}",
                "      standard: tableschema/2.0",
                "  distributions:",
                "    - path: /data/sismos_consolidado.csv",
                f"      sha256: {cons_csv_sha}",
                "      media_type: text/csv",
                "      format: csv",
                f"      byte_size: {cons_csv_sz}",
                "    - path: /data/sismos_consolidado.parquet",
                f"      sha256: {cons_pq_sha}",
                "      media_type: application/vnd.apache.parquet",
                "      format: parquet",
                f"      byte_size: {cons_pq_sz}",
                "  lineage:",
                "    - relation: prov:wasDerivedFrom",
                '      ref: "https://github.com/andres-chirinos/sismos/blob/main/bundles.yaml"',
                "      engine: python",
                "      job: pipelines/consolidate.py",
                '      repository: "https://github.com/andres-chirinos/sismos"',
                "  relations:",
                "    - predicate: dct:spatial",
                "      ref: wikidata:Q750",
                "    - predicate: skos:related",
                "      path: /datasets/sismos_fuentes_enlace.md",
                "    - predicate: skos:related",
                "      path: /rules/metodologia_consolidacion_y_atribucion.md",
                "---",
                "",
                "# Catálogo Sísmico Consolidado Multiagencia — Cuadrante de Bolivia",
                "",
                f"Tabla maestra deduplicada con **`{len(cons_df):,}` eventos sísmicos físicos únicos** en el cuadrante `[-75.0, -28.0, -52.0, -5.0]` (`{t_start}` a `{t_end}`), generada por `pipelines/consolidate.py` a partir de `8` bundles fuente independientes ({counts_summary}).[^contrato-dp][^regla-consolidacion]",
                "",
                f"- **Eventos triangulados por `>= 2` agencias:** `{n_multi:,}` (`{100.0 * n_multi / max(len(cons_df), 1):.1f}%`).",
                f"- **Eventos dentro del bounding box de Bolivia (`[-69.64, -22.90, -57.45, -9.67]`):** `{n_bol:,}`.",
                f"- **Eventos con tensor de momento `Mw` y planos nodales (`Global CMT`):** `{n_gcmt:,}`.",
                "- **Atribución íntegra:** cada fila incluye `fuentes_lista`, `subagencias_contribuyentes`, `licencias_involucradas` y `atribucion_fuentes`, complementados por la trazabilidad 1:N en [Tabla Puente de Enlace y Atribución por Fuente](sismos_fuentes_enlace.md).",
                "",
                "Los nombres de columnas, tipos y restricciones residen exclusivamente en [`sismos_consolidado.schema.json`](../data/sismos_consolidado.schema.json).[^contrato-dp]",
                "",
                "[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema `/data/sismos_consolidado.schema.json`.",
                "[^regla-consolidacion]: Metodología normativa de clustering, jerarquía preferida y atribución en `/rules/metodologia_consolidacion_y_atribucion.md`.",
            ]
        ),
    )

    # datasets/sismos_fuentes_enlace.md
    write_lf(
        bundle_dir / "datasets" / "sismos_fuentes_enlace.md",
        "\n".join(
            [
                "---",
                "type: Dataset",
                'title: "Tabla Puente de Enlace y Atribución por Fuente (`sismos_fuentes_enlace`)"',
                'description: "Tabla relacional 1:N que vincula cada evento físico consolidado con todos sus registros fuente originales, distancias al consenso, URLs oficiales, licencias y textos de atribución institucional."',
                'resource: "/data/sismos_fuentes_enlace.csv"',
                "tags:",
                "  - sismologia",
                "  - atribucion",
                "  - linaje",
                "  - triangulacion",
                '  - "TLP:CLEAR"',
                "sources:",
                "  - id: contrato-dp",
                '    resource: "/data/datapackage.yaml"',
                '    title: "Data Package del Catálogo Sísmico Consolidado"',
                "  - id: regla-consolidacion",
                '    resource: "/rules/metodologia_consolidacion_y_atribucion.md"',
                '    title: "Metodología de Consolidación, Deduplicación y Atribución Multiagencia"',
                "generated:",
                f"  by: {json.dumps(GENERATED_BY)}",
                f"  at: {json.dumps(generated_at)}",
                "x-odkn:",
                "  labels:",
                "    pref_label:",
                '      es: "Tabla Puente de Enlace y Atribución por Fuente"',
                '      en: "Multi-Agency Seismic Attribution and Source Bridge Table"',
                "  coverage:",
                "    temporal:",
                f"      start: {json.dumps(t_start)}",
                f"      end: {json.dumps(t_end)}",
                '      accrual_periodicity: "PT12H"',
                f"    spatial_bbox: {json.dumps(BBOX_CUADRANTE_BOLIVIA)}",
                "  contracts:",
                "    - path: /data/sismos_fuentes_enlace.schema.json",
                f"      sha256: {br_sch_sha}",
                "      standard: tableschema/2.0",
                "  distributions:",
                "    - path: /data/sismos_fuentes_enlace.csv",
                f"      sha256: {br_csv_sha}",
                "      media_type: text/csv",
                "      format: csv",
                f"      byte_size: {br_csv_sz}",
                "    - path: /data/sismos_fuentes_enlace.parquet",
                f"      sha256: {br_pq_sha}",
                "      media_type: application/vnd.apache.parquet",
                "      format: parquet",
                f"      byte_size: {br_pq_sz}",
                "  lineage:",
                "    - relation: prov:wasDerivedFrom",
                '      ref: "https://github.com/andres-chirinos/sismos/blob/main/bundles.yaml"',
                "      engine: python",
                "      job: pipelines/consolidate.py",
                '      repository: "https://github.com/andres-chirinos/sismos"',
                "  relations:",
                "    - predicate: dct:spatial",
                "      ref: wikidata:Q750",
                "    - predicate: skos:related",
                "      path: /datasets/sismos_consolidado.md",
                "    - predicate: skos:related",
                "      path: /classifications/agencias_atribucion.md",
                "    - predicate: skos:related",
                "      path: /rules/metodologia_consolidacion_y_atribucion.md",
                "---",
                "",
                "# Tabla Puente de Enlace y Atribución por Fuente (`sismos_fuentes_enlace`)",
                "",
                f"Contiene los **`{len(bridge_df):,}` registros fuente originales** provenientes de los `8` bundles del repositorio enlazados mediante `evento_consolidado_id` hacia [Catálogo Sísmico Consolidado Multiagencia](sismos_consolidado.md) y mediante `agencia_codigo` hacia [Agencias Sísmicas y Atribución Institucional](../classifications/agencias_atribucion.md).[^contrato-dp][^regla-consolidacion]",
                "",
                "Permite auditar exactamente qué agencia aportó el hipocentro preferido (`es_hipocentro_preferido`), cuál aportó la magnitud preferida (`es_magnitud_preferida`), cuál fue la discrepancia espacial (`distancia_consenso_km`) y temporal (`delta_segundos_consenso`) de cada solución, y conservar intacta la licencia (`licencia_origen`) y la atribución institucional completa en 3FN (`agencia_codigo`, `evento_id_agencia`, `contribuyente_original`).",
                "",
                "[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema `/data/sismos_fuentes_enlace.schema.json`.",
                "[^regla-consolidacion]: Metodología de consolidación y atribución en `/rules/metodologia_consolidacion_y_atribucion.md`.",
            ]
        ),
    )

    # variables/
    c_vars = [
        ("sismos_consolidado", "evento_consolidado_id", "Identificador de Evento Consolidado (`evento_consolidado_id`)", "Clave primaria determinística que agrupa todas las soluciones multiagencia de un mismo evento físico."),
        ("sismos_consolidado", "fecha_hora_utc", "Fecha y Hora UTC Preferida (`fecha_hora_utc`)", "Tiempo de origen UTC de la solución hipocentral preferida del evento consolidado."),
        ("sismos_consolidado", "magnitud_preferida", "Magnitud Preferida (`magnitud_preferida`)", "Magnitud seleccionada según la jerarquía científica (`GCMT Mw > GFZ > USGS > ISC > OSC > CSN > EMSC > USP-BR`)."),
        ("sismos_consolidado", "profundidad_preferida_km", "Profundidad Preferida (`profundidad_preferida_km`)", "Profundidad focal en kilómetros de la solución hipocentral preferida (`ISC > CSN reloc > OSC > USGS > GFZ > EMSC > USP-BR > GCMT`)."),
        ("sismos_consolidado", "n_fuentes", "Número de Fuentes Concordantes (`n_fuentes`)", "Cantidad de agencias/bundles independientes que detectaron y triangulan el mismo evento físico."),
        ("sismos_consolidado", "atribucion_fuentes", "Atribución Multiagencia (`atribucion_fuentes`)", "Cita institucional estructurada con todas las agencias e identificadores fuente que contribuyen al evento consolidado."),
    ]
    v_idx = ["# Variables", ""]
    for res_n, col, vtitle, vdesc in c_vars:
        v_idx.append(f"* [{vtitle}]({col}.md) - {vdesc}")
        write_lf(
            bundle_dir / "variables" / f"{col}.md",
            "\n".join(
                [
                    "---",
                    "type: Variable",
                    f"title: {json.dumps(vtitle, ensure_ascii=False)}",
                    f"description: {json.dumps(vdesc, ensure_ascii=False)}",
                    f"resource: {json.dumps(f'/data/datapackage.yaml#{res_n}/{col}')}",
                    "tags:",
                    "  - variable",
                    "  - consolidado",
                    '  - "TLP:CLEAR"',
                    "sources:",
                    "  - id: contrato-dp",
                    '    resource: "/data/datapackage.yaml"',
                    '    title: "Data Package del Catálogo Sísmico Consolidado"',
                    "  - id: regla-consolidacion",
                    '    resource: "/rules/metodologia_consolidacion_y_atribucion.md"',
                    '    title: "Metodología de Consolidación, Deduplicación y Atribución Multiagencia"',
                    "generated:",
                    f"  by: {json.dumps(GENERATED_BY)}",
                    f"  at: {json.dumps(generated_at)}",
                    "x-odkn:",
                    "  relations:",
                    "    - predicate: skos:related",
                    "      path: /datasets/sismos_consolidado.md",
                    "---",
                    "",
                    f"# {vtitle}",
                    "",
                    f"{vdesc}[^regla-consolidacion]",
                    "",
                    "El tipo físico y las restricciones residen exclusivamente en [`sismos_consolidado.schema.json`](../data/sismos_consolidado.schema.json).[^contrato-dp]",
                    "",
                    "[^contrato-dp]: Contrato físico en `/data/datapackage.yaml`.",
                    "[^regla-consolidacion]: Regla metodológica en `/rules/metodologia_consolidacion_y_atribucion.md`.",
                ]
            ),
        )
    write_lf(bundle_dir / "variables" / "index.md", "\n".join(v_idx))

    # rules/
    write_lf(
        bundle_dir / "rules" / "index.md",
        "\n".join(
            [
                "# Reglas de Consolidación",
                "",
                "* [Metodología de Consolidación, Deduplicación y Atribución Multiagencia](metodologia_consolidacion_y_atribucion.md) - Algoritmo de asociación espacio-temporal, jerarquía de soluciones preferidas y trazabilidad de licencias.",
            ]
        ),
    )
    write_lf(
        bundle_dir / "rules" / "metodologia_consolidacion_y_atribucion.md",
        "\n".join(
            [
                "---",
                "type: Rule",
                'title: "Metodología de Consolidación, Deduplicación y Atribución Multiagencia"',
                'description: "Regla determinística que define el clustering espacio-temporal, la prevención de colapso de réplicas, la jerarquía científica de soluciones preferidas y la preservación íntegra de atribuciones y licencias."',
                "tags:",
                "  - rule",
                "  - consolidacion",
                "  - deduplicacion",
                "  - atribucion",
                '  - "TLP:CLEAR"',
                "sources:",
                "  - id: dp-cons",
                '    resource: "/data/datapackage.yaml"',
                '    title: "Data Package del Catálogo Sísmico Consolidado"',
                "  - id: repo-bundles",
                '    resource: "https://github.com/andres-chirinos/sismos/blob/main/bundles.yaml"',
                '    title: "Registro Maestro de Bundles ODKN (bundles.yaml)"',
                "generated:",
                f"  by: {json.dumps(GENERATED_BY)}",
                f"  at: {json.dumps(generated_at)}",
                "x-odkn:",
                "  relations:",
                "    - predicate: skos:related",
                "      path: /datasets/sismos_consolidado.md",
                "    - predicate: skos:related",
                "      path: /datasets/sismos_fuentes_enlace.md",
                "---",
                "",
                "# Metodología de Consolidación, Deduplicación y Atribución Multiagencia",
                "",
                "La consolidación ejecutada por `pipelines/consolidate.py` agrupa las soluciones publicadas por los `8` bundles independientes del catálogo (`bundles/osc`, `bundles/usgs`, `bundles/emsc`, `bundles/gfz`, `bundles/usp_br`, `bundles/isc`, `bundles/gcmt` y `bundles/csn_cl`) dentro del cuadrante `[-75.0, -28.0, -52.0, -5.0]` desde `2009-01-01`.[^repo-bundles][^dp-cons]",
                "",
                "## 1. Reglas de Asociación y Deduplicación (Union-Find con Guarda de Diámetro)",
                "",
                "- **Ventana temporal:** `|Δt_UTC| <= 30 s` por par, con guarda de diámetro máximo `<= 45 s` por clúster.",
                "- **Distancia epicentral Haversine:** `<= 75.0 km`.",
                "- **Tolerancia de profundidad:** `<= 50.0 km` cuando ambas soluciones tienen profundidad numérica (`<= 75.0 km` si alguna emplea profundidad fija estándar `10`, `12` o `33 km`).",
                "- **Tolerancia de magnitud:** `<= 1.0` (`<= 1.3` cuando intervienen `gcmt` o `csn_cl` por diferencias de escala `Mw` vs `ML`).",
                "- **No colapso de réplicas:** nunca se fusionan dos registros distintos de la misma agencia en un mismo clúster, salvo duplicados físicos exactos conocidos dentro de `osc` (`|Δt| <= 2 s`, `<= 10 km`, `|ΔM| <= 0.5`).",
                "",
                "## 2. Jerarquía Científica de Solución Preferida y Consenso",
                "",
                "- **Hipocentro preferido:** `isc` (relocalizado global) > `csn_cl` (relocalizado) > `osc` (red local Bolivia) > `usgs` > `gfz` > `emsc` > `usp_br` > `gcmt`.",
                "- **Magnitud preferida:** `gcmt` (`Mw`) > `gfz` > `usgs` > `isc` > `osc` > `csn_cl` > `emsc` > `usp_br`.",
                "- Adicionalmente se conservan los promedios aritméticos de consenso (`*_consenso`), las desviaciones estándar poblacionales (`std_*`) y la distancia máxima al consenso (`max_distancia_epicentral_km`).",
                "",
                "## 3. Atribución Obligatoria y Trazabilidad de Licencias",
                "",
                "- Ningún evento consolidado pierde su procedencia: cada fila de `sismos_consolidado` declara `fuentes_lista`, `subagencias_contribuyentes` (preservando aportes de `CSN`/`GUC`, `IGP`/`LIM`, `INPRES`/`SJA` dentro de EMSC/ISC), `licencias_involucradas` y `atribucion_fuentes`.",
                "- La tabla puente `sismos_fuentes_enlace` preserva el 100 % de los registros originales (`evento_consolidado_id`, `agencia_codigo`, `evento_id_agencia`, `contribuyente_original`, `licencia_origen`), y se une en 3FN por `agencia_codigo` con [Agencias Sísmicas y Atribución Institucional](../classifications/agencias_atribucion.md) para reconstruir los enlaces oficiales y los textos completos de cita institucional sin duplicar cadenas repetitivas.",
                "",
                "## 4. Re-triangulación Incremental y Tolerancia a Fallos de Fuentes",
                "",
                "- **Aislamiento ante indisponibilidad temporal:** cuando una agencia externa falla o excede los tiempos de espera de red, la extracción persiste de forma atómica únicamente los bundles que completaron sin errores y conserva intacto en disco el último snapshot válido de la fuente caída, evitando cualquier pérdida de datos históricos.",
                "- **Re-clustering determinístico completo:** cada ejecución de `pipelines/consolidate.py` reconstruye el grafo Union-Find sobre la totalidad de los bundles disponibles en disco. Cuando una fuente previamente fuera de línea se restablece y recupera la ventana temporal pendiente, sus registros se fusionan automáticamente con los eventos que habían quedado respaldados por menos agencias: incrementan `n_fuentes`, recalculan las estadísticas de consenso y dispersión, y promueven la solución hipocentral o la magnitud preferida según la jerarquía de la sección 2 (p. ej. actualización a `Mw` de `gfz` o `gcmt`).",
                "- **Auditoría de diferencias de re-triangulación:** antes de sobrescribir las tablas del catálogo consolidado, el consolidador toma una instantánea de los enlaces previos `(agencia_codigo, evento_id_agencia)` y cuantifica el delta neto de eventos físicos, enlaces añadidos por agencia, eventos existentes que ganaron nuevas agencias y eventos cuya magnitud preferida fue promovida.",
                "",
                "[^dp-cons]: Contratos de Plano 0 del catálogo consolidado en `/data/datapackage.yaml`.",
                "[^repo-bundles]: Registro maestro de bundles en `bundles.yaml` del repositorio `andres-chirinos/sismos`.",
            ]
        ),
    )

    # computations/
    write_lf(
        bundle_dir / "computations" / "index.md",
        "\n".join(
            [
                "# Computaciones Atestadas",
                "",
                "* [Resumen de Triangulación y Cobertura Multiagencia](resumen_triangulacion_consolidada.md) - Consulta DuckDB sobre `sismos_consolidado.parquet` y `sismos_fuentes_enlace.parquet` que resume eventos por año, triangulación multiagencia y dispersión.",
            ]
        ),
    )
    write_lf(
        bundle_dir / "computations" / "resumen_triangulacion_consolidada.md",
        "\n".join(
            [
                "---",
                "type: Attested Computation",
                'title: "Resumen de Triangulación y Cobertura Multiagencia"',
                'description: "Consulta DuckDB reproducible sobre sismos_consolidado.parquet que cuantifica por año los eventos físicos únicos, el porcentaje triangulado por >=2 agencias, la dispersión epicentral y los eventos dentro del recuadro de Bolivia."',
                'runtime: "duckdb"',
                "parameters:",
                "  - name: solo_bolivia",
                "    type: boolean",
                '    description: "Si es true, restringe el resumen al recuadro nacional de Bolivia [-69.64, -22.90, -57.45, -9.67]."',
                "  - name: min_magnitud",
                "    type: number",
                '    description: "Magnitud preferida mínima inclusiva a incluir en el resumen (ej. 3.0)."',
                "tags:",
                "  - computation",
                "  - duckdb",
                "  - triangulacion",
                "  - consolidado",
                '  - "TLP:CLEAR"',
                "sources:",
                "  - id: src-consolidado",
                '    resource: "/datasets/sismos_consolidado.md"',
                '    title: "Catálogo Sísmico Consolidado Multiagencia — Cuadrante de Bolivia"',
                "  - id: src-regla",
                '    resource: "/rules/metodologia_consolidacion_y_atribucion.md"',
                '    title: "Metodología de Consolidación, Deduplicación y Atribución Multiagencia"',
                "generated:",
                f"  by: {json.dumps(GENERATED_BY)}",
                f"  at: {json.dumps(generated_at)}",
                "x-odkn:",
                "  relations:",
                "    - predicate: skos:related",
                "      path: /datasets/sismos_consolidado.md",
                "    - predicate: skos:related",
                "      path: /rules/metodologia_consolidacion_y_atribucion.md",
                "---",
                "",
                "# Resumen de Triangulación y Cobertura Multiagencia",
                "",
                "Resume anualmente el [Catálogo Sísmico Consolidado Multiagencia](../datasets/sismos_consolidado.md)[^src-consolidado] conforme a [Metodología de Consolidación, Deduplicación y Atribución Multiagencia](../rules/metodologia_consolidacion_y_atribucion.md).[^src-regla]",
                "",
                "*(Al ser una computación sin firma criptográfica humana aún, `executor` y `attester` se omiten intencionalmente, generando únicamente el aviso informativo esperado `I205` en `validate.py --strict`.)*",
                "",
                "# Computation",
                "",
                "```sql",
                "SELECT",
                "  EXTRACT(YEAR FROM CAST(fecha_hora_utc AS TIMESTAMP))::INTEGER AS anio_utc,",
                "  COUNT(*) AS eventos_fisicos_unicos,",
                "  COUNT(*) FILTER (WHERE n_fuentes >= 2) AS eventos_triangulados_2plus,",
                "  COUNT(*) FILTER (WHERE n_fuentes >= 3) AS eventos_triangulados_3plus,",
                "  COUNT(*) FILTER (WHERE mw_gcmt IS NOT NULL) AS eventos_con_tensor_gcmt,",
                "  ROUND(AVG(n_fuentes), 2) AS promedio_fuentes,",
                "  ROUND(AVG(max_distancia_epicentral_km), 2) AS dist_max_prom_km,",
                "  ROUND(MAX(magnitud_preferida), 2) AS magnitud_maxima",
                "FROM read_parquet('data/sismos_consolidado.parquet')",
                "WHERE (NOT $solo_bolivia OR en_bolivia_bbox)",
                "  AND (magnitud_preferida IS NULL OR magnitud_preferida >= $min_magnitud)",
                "GROUP BY 1",
                "ORDER BY 1 DESC;",
                "```",
                "",
                "[^src-consolidado]: Catálogo maestro deduplicado en `/datasets/sismos_consolidado.md`.",
                "[^src-regla]: Regla metodológica en `/rules/metodologia_consolidacion_y_atribucion.md`.",
            ]
        ),
    )

    # Layer 2 & Layer 3 sidecars for both datasets
    for dslug, rname, c_sz, p_sz in [
        ("sismos_consolidado", "sismos_consolidado", cons_csv_sz, cons_pq_sz),
        ("sismos_fuentes_enlace", "sismos_fuentes_enlace", br_csv_sz, br_pq_sz),
    ]:
        write_json_lf(
            bundle_dir / ".odkn" / "access" / "datasets" / f"{dslug}.access.json",
            {
                "schema_version": "0.4",
                "concept_id": f"datasets/{dslug}",
                "resources": [
                    {
                        "id": f"{dslug}-parquet-l0",
                        "access_kind": "tabular-descriptor",
                        "distribution_ref": f"data/{rname}.parquet",
                        "contract_ref": f"data/{rname}.schema.json",
                        "connector_id": "duckdb-tabular",
                        "capabilities": ["sql-filter", "column-projection", "aggregation"],
                        "max_bytes_hint": max(10_485_760, p_sz * 2),
                    },
                    {
                        "id": f"{dslug}-csv-l0",
                        "access_kind": "tabular-descriptor",
                        "distribution_ref": f"data/{rname}.csv",
                        "contract_ref": f"data/{rname}.schema.json",
                        "connector_id": "duckdb-tabular",
                        "capabilities": ["sql-filter", "streaming-csv"],
                        "max_bytes_hint": max(20_971_520, c_sz * 2),
                    },
                ],
            },
        )
        write_json_lf(
            bundle_dir / ".odkn" / "policy" / "datasets" / f"{dslug}.policy.json",
            {
                "schema_version": "0.3",
                "concept_id": f"datasets/{dslug}",
                "authoritative": False,
                "access_tier_hint": "L0",
                "client_guardrails": {
                    "allow_external_llm_context": True,
                    "has_personal_data": False,
                },
            },
        )


def run_consolidation(
    status_file: Path | str | None = _UNSET,
    *,
    bundle_root: Path | str | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    generated_at = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    log_date = now_utc.strftime("%Y-%m-%d")

    bundles_dir = Path(bundle_root) if bundle_root is not None else REPO_ROOT / "bundles"
    if status_file is _UNSET:
        resolved_status_file: Path | None = (
            bundles_dir.parent / "pipelines" / "sync_status.json"
            if bundle_root is not None
            else REPO_ROOT / "pipelines" / "sync_status.json"
        )
    elif status_file is None:
        resolved_status_file = None
    else:
        resolved_status_file = Path(status_file)

    prev_unique_events, prev_bridge_links, prev_links = load_previous_consolidation_snapshot(
        bundles_dir / "consolidado"
    )

    all_records: list[dict[str, Any]] = []
    source_counts: dict[str, int] = {}

    osc_recs = _load_osc_unified(bundle_root=bundles_dir)
    source_counts["osc"] = len(osc_recs)
    all_records.extend(osc_recs)

    for slug, rname in [
        ("usgs", "fdsn_events"),
        ("emsc", "fdsn_events"),
        ("gfz", "fdsn_events"),
        ("usp_br", "fdsn_events"),
        ("isc", "fdsn_events"),
        ("gcmt", "gcmt_moment_tensors"),
        ("csn_cl", "fdsn_events"),
    ]:
        recs = _load_open_source_bundle(slug, rname, bundle_root=bundles_dir)
        source_counts[slug] = len(recs)
        all_records.extend(recs)

    logging.info("[consolidate] Total registros fuente en cuadrante: %d. Ejecutando clustering...", len(all_records))
    clusters = _cluster_events(all_records)
    logging.info("[consolidate] Clustering completado: %d eventos físicos únicos.", len(clusters))

    hypo_rank = {a: idx for idx, a in enumerate(HYPO_PRIORITY)}
    mag_rank = {a: idx for idx, a in enumerate(MAG_PRIORITY)}

    cons_rows: list[dict[str, Any]] = []
    bridge_rows: list[dict[str, Any]] = []
    used_ids: dict[str, int] = {}

    for cluster in clusters:
        hypo_pick = min(cluster, key=lambda r: (hypo_rank.get(r["agencia_codigo"], 99), r["epoch"], r["evento_id_agencia"]))
        mag_candidates = [r for r in cluster if r["magnitud"] is not None]
        mag_pick = (
            min(mag_candidates, key=lambda r: (mag_rank.get(r["agencia_codigo"], 99), r["epoch"], r["evento_id_agencia"]))
            if mag_candidates
            else None
        )

        dt_pref = datetime.datetime.strptime(hypo_pick["fecha_hora_utc"], "%Y-%m-%d %H:%M:%S")
        dt_bol = dt_pref - datetime.timedelta(hours=4)

        lat_c = round(sum(r["latitud"] for r in cluster) / len(cluster), 5)
        lon_c = round(sum(r["longitud"] for r in cluster) / len(cluster), 5)
        depths = [r["profundidad_km"] for r in cluster if r["profundidad_km"] is not None]
        mags = [r["magnitud"] for r in cluster if r["magnitud"] is not None]

        prof_c = round(sum(depths) / len(depths), 2) if depths else None
        mag_c = round(sum(mags) / len(mags), 2) if mags else None

        std_lat = round(statistics.pstdev([r["latitud"] for r in cluster]), 5) if len(cluster) > 1 else None
        std_lon = round(statistics.pstdev([r["longitud"] for r in cluster]), 5) if len(cluster) > 1 else None
        std_prof = round(statistics.pstdev(depths), 2) if len(depths) > 1 else None
        std_mag = round(statistics.pstdev(mags), 3) if len(mags) > 1 else None

        dists = [_haversine_km(lat_c, lon_c, r["latitud"], r["longitud"]) for r in cluster]
        max_dist = round(max(dists), 2) if len(cluster) > 1 else 0.0

        # ID determinístico estable
        lat_tag = f"{int(round(abs(hypo_pick['latitud']) * 100)):04d}{'s' if hypo_pick['latitud'] < 0 else 'n'}"
        lon_tag = f"{int(round(abs(hypo_pick['longitud']) * 100)):04d}{'w' if hypo_pick['longitud'] < 0 else 'e'}"
        base_id = f"bol-{dt_pref.strftime('%Y%m%d-%H%M%S')}-{lat_tag}-{lon_tag}"
        if base_id in used_ids:
            used_ids[base_id] += 1
            ev_cons_id = f"{base_id}-{used_ids[base_id]}"
        else:
            used_ids[base_id] = 1
            ev_cons_id = base_id

        # Región de referencia: preferir OSC local, luego USGS, luego primera no vacía
        osc_regs = [r["region_texto"] for r in cluster if r["agencia_codigo"] == "osc" and r["region_texto"]]
        usgs_regs = [r["region_texto"] for r in cluster if r["agencia_codigo"] == "usgs" and r["region_texto"]]
        any_regs = [r["region_texto"] for r in cluster if r["region_texto"]]
        region_ref = osc_regs[0] if osc_regs else (usgs_regs[0] if usgs_regs else (any_regs[0] if any_regs else ""))

        # GCMT focal mechanism & OSC intensity
        gcmt_recs = [r for r in cluster if r["agencia_codigo"] == "gcmt"]
        gcmt_first = gcmt_recs[0] if gcmt_recs else None
        osc_intens = next((r["intensidad_mm"] for r in cluster if r["intensidad_mm"]), "")

        agencies_sorted = sorted({r["agencia_codigo"] for r in cluster})
        sub_contribs = sorted(
            {
                c.upper()
                for r in cluster
                for c in (r["autor_solucion"], r["contribuyente_original"])
                if c and c.upper() not in {"US", "USGS", "EMSC", "GFZ", "ISC", "GCMT", "OSC", "USP"}
            }
        )
        licenses_sorted = sorted({r["licencia_origen"] for r in cluster if r["licencia_origen"]})
        attrib_parts = []
        for r in sorted(cluster, key=lambda x: (x["agencia_codigo"], x["evento_id_agencia"])):
            attrib_parts.append(f"{r['agencia_codigo'].upper()}:{r['evento_id_agencia']}")
        attrib_str = " | ".join(attrib_parts)

        prof_pref = hypo_pick["profundidad_km"] if hypo_pick["profundidad_km"] is not None else prof_c
        en_bol = bool(
            BO_MIN_LAT <= hypo_pick["latitud"] <= BO_MAX_LAT and BO_MIN_LON <= hypo_pick["longitud"] <= BO_MAX_LON
        )

        cons_rows.append(
            {
                "evento_consolidado_id": ev_cons_id,
                "fecha_hora_utc": hypo_pick["fecha_hora_utc"],
                "fecha_hora_bolivia": dt_bol.strftime("%Y-%m-%d %H:%M:%S"),
                "en_bolivia_bbox": en_bol,
                "region_referencia": region_ref,
                "latitud_preferida": round(hypo_pick["latitud"], 5),
                "longitud_preferida": round(hypo_pick["longitud"], 5),
                "profundidad_preferida_km": round(prof_pref, 3) if prof_pref is not None else None,
                "agencia_hipocentro_preferida": hypo_pick["agencia_codigo"],
                "magnitud_preferida": round(mag_pick["magnitud"], 2) if mag_pick is not None else None,
                "tipo_magnitud_preferida": mag_pick["tipo_magnitud"] if mag_pick is not None else "",
                "agencia_magnitud_preferida": mag_pick["agencia_codigo"] if mag_pick is not None else "",
                "latitud_consenso": lat_c,
                "longitud_consenso": lon_c,
                "profundidad_consenso_km": prof_c,
                "magnitud_consenso": mag_c,
                "std_latitud": std_lat,
                "std_longitud": std_lon,
                "std_profundidad_km": std_prof,
                "std_magnitud": std_mag,
                "max_distancia_epicentral_km": max_dist,
                "categoria_profundidad_estandar": _depth_cat_std(prof_pref),
                "categoria_profundidad_osc_2026": _depth_cat_osc2026(prof_pref),
                "mw_gcmt": round(gcmt_first["mw_gcmt"], 2) if gcmt_first and gcmt_first["mw_gcmt"] is not None else None,
                "strike_1": gcmt_first["strike_1"] if gcmt_first else None,
                "dip_1": gcmt_first["dip_1"] if gcmt_first else None,
                "rake_1": gcmt_first["rake_1"] if gcmt_first else None,
                "intensidad_mm_osc": osc_intens,
                "n_fuentes": len(agencies_sorted),
                "n_registros_origen": len(cluster),
                "fuentes_lista": ",".join(agencies_sorted),
                "subagencias_contribuyentes": ",".join(sub_contribs),
                "licencias_involucradas": ",".join(licenses_sorted),
                "atribucion_fuentes": attrib_str,
            }
        )

        for r, d_km in zip(cluster, dists):
            bridge_rows.append(
                {
                    "evento_consolidado_id": ev_cons_id,
                    "agencia_codigo": r["agencia_codigo"],
                    "evento_id_agencia": r["evento_id_agencia"],
                    "fecha_hora_utc": r["fecha_hora_utc"],
                    "latitud": round(r["latitud"], 5),
                    "longitud": round(r["longitud"], 5),
                    "profundidad_km": round(r["profundidad_km"], 3) if r["profundidad_km"] is not None else None,
                    "magnitud": round(r["magnitud"], 2) if r["magnitud"] is not None else None,
                    "tipo_magnitud": r["tipo_magnitud"],
                    "autor_solucion": r["autor_solucion"],
                    "contribuyente_original": r["contribuyente_original"],
                    "delta_segundos_consenso": round(abs(r["epoch"] - hypo_pick["epoch"]), 2),
                    "distancia_consenso_km": round(d_km, 2),
                    "es_hipocentro_preferido": (
                        r["agencia_codigo"] == hypo_pick["agencia_codigo"]
                        and r["evento_id_agencia"] == hypo_pick["evento_id_agencia"]
                    ),
                    "es_magnitud_preferida": (
                        mag_pick is not None
                        and r["agencia_codigo"] == mag_pick["agencia_codigo"]
                        and r["evento_id_agencia"] == mag_pick["evento_id_agencia"]
                    ),
                    "licencia_origen": r["licencia_origen"],
                }
            )

    cons_schema, bridge_schema = _consolidate_schemas()
    cons_cols = [f["name"] for f in cons_schema["fields"]]
    bridge_cols = [f["name"] for f in bridge_schema["fields"]]

    if cons_rows:
        cons_df = pd.DataFrame(cons_rows)
        cons_df = cons_df.sort_values(by=["fecha_hora_utc", "evento_consolidado_id"], ascending=[False, False]).reset_index(drop=True)
    else:
        cons_df = pd.DataFrame(columns=cons_cols)
    for ic in ("strike_1", "dip_1", "rake_1"):
        cons_df[ic] = pd.to_numeric(cons_df[ic], errors="coerce").astype("Int64")

    if bridge_rows:
        bridge_df = pd.DataFrame(bridge_rows)
        bridge_df = bridge_df.sort_values(
            by=["fecha_hora_utc", "evento_consolidado_id", "agencia_codigo", "evento_id_agencia"],
            ascending=[False, False, True, True],
        ).reset_index(drop=True)
    else:
        bridge_df = pd.DataFrame(columns=bridge_cols)

    metrics = compute_retriangulation_metrics(
        prev_unique_events,
        prev_bridge_links,
        prev_links,
        cons_df,
        bridge_df,
        ran_at_utc=generated_at,
    )

    build_consolidated_bundle(
        cons_df,
        bridge_df,
        source_counts,
        generated_at=generated_at,
        log_date=log_date,
        bundle_root=bundles_dir,
        retriangulation_metrics=metrics,
    )

    if resolved_status_file is not None:
        update_sync_status_consolidation(resolved_status_file, metrics)

    logging.info(
        "[consolidate] Listo bundles/consolidado: %d eventos únicos (%+d), %d enlaces (%+d), %d eventos >=2 fuentes, %d eventos enriquecidos con nuevas agencias, %d magnitudes promovidas.",
        len(cons_df),
        metrics["net_new_events"],
        len(bridge_df),
        metrics["net_new_links"],
        int((cons_df["n_fuentes"] >= 2).sum()) if not cons_df.empty else 0,
        metrics["events_gained_agencies"],
        metrics["events_upgraded_magnitude"],
    )
    return cons_df, bridge_df


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Consolida, triangula y audita diferencias multiagencia para bundles/consolidado."
    )
    parser.add_argument(
        "--status-file",
        default=None,
        help="Ruta a pipelines/sync_status.json para registrar métricas de re-triangulación (por defecto: pipelines/sync_status.json).",
    )
    parser.add_argument(
        "--bundle-root",
        default=None,
        help="Directorio raíz alternativo de bundles (por defecto: bundles/).",
    )
    return parser.parse_args(argv)


if __name__ == "__main__":
    cli_args = _parse_args()
    run_consolidation(
        status_file=Path(cli_args.status_file) if cli_args.status_file else _UNSET,
        bundle_root=Path(cli_args.bundle_root) if cli_args.bundle_root else None,
    )
