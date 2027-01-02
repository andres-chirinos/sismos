#!/usr/bin/env python3
"""Read-only synchronization script from ../bundles/ into gitignored dashboard/public/data/.

Generates compact, domain-focused JSON and clean CSV downloads for the editorial
seismic explorer (Resumen, Mapa, Probabilidad, Territorio, Datos) without ever
modifying any file under bundles/.
"""
from __future__ import annotations

import datetime
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from shapely.geometry import Point, shape
from shapely.prepared import prep

DASHBOARD_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = DASHBOARD_ROOT.parent
BUNDLES_ROOT = REPO_ROOT / "bundles"
SYNC_STATUS_PATH = REPO_ROOT / "pipelines" / "sync_status.json"
GEO_DIR = DASHBOARD_ROOT / "src" / "data" / "geo"
OUT_DIR = DASHBOARD_ROOT / "public" / "data"
DL_DIR = OUT_DIR / "downloads"

AGENCY_LABELS: dict[str, str] = {
    "osc": "Observatorio San Calixto (Bolivia)",
    "usgs": "USGS (Estados Unidos)",
    "emsc": "EMSC (Europa)",
    "gfz": "GFZ GEOFON (Alemania)",
    "usp_br": "USP / RSBR (Brasil)",
    "isc": "ISC (Reino Unido)",
    "gcmt": "Global CMT (Estados Unidos)",
    "csn_cl": "CSN (Chile)",
}

AGENCY_SHORT: dict[str, str] = {
    "osc": "OSC Bolivia",
    "usgs": "USGS",
    "emsc": "EMSC",
    "gfz": "GFZ",
    "usp_br": "USP Brasil",
    "isc": "ISC",
    "gcmt": "Global CMT",
    "csn_cl": "CSN Chile",
}

AGENCY_STATUS_ES: dict[str, str] = {
    "active": "Activa",
    "frozen_snapshot": "Archivo histórico",
    "suspended_automation": "Histórico (actualización pausada)",
}

DEPTH_LABEL_ES: dict[str, str] = {
    "superficial": "Superficial",
    "intermedio": "Intermedia",
    "profundo": "Profunda",
    "sin_dato_numerico": "Sin dato",
}


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))


def load_sync_status() -> dict[str, Any]:
    """Read optional pipelines/sync_status.json strictly read-only, defaulting cleanly if absent."""
    if not SYNC_STATUS_PATH.is_file():
        return {}
    try:
        data = json.loads(SYNC_STATUS_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def load_bolivia_departments() -> list[dict[str, Any]]:
    geo = json.loads((GEO_DIR / "bolivia_departments.json").read_text(encoding="utf-8"))
    depts = []
    for feat in geo["features"]:
        geom = shape(feat["geometry"])
        depts.append(
            {
                "code": feat["properties"]["code"],
                "name": feat["properties"]["name"],
                "cx": feat["properties"]["cx"],
                "cy": feat["properties"]["cy"],
                "geom": geom,
                "prep": prep(geom),
                "bounds": geom.bounds,  # minx, miny, maxx, maxy
            }
        )
    return depts


def assign_departments(lats: np.ndarray, lons: np.ndarray, depts: list[dict[str, Any]]) -> list[str]:
    out = [""] * len(lats)
    # Fast bbox pre-filter
    for i in range(len(lats)):
        lat = float(lats[i])
        lon = float(lons[i])
        if not (-23.0 <= lat <= -9.5 and -69.8 <= lon <= -57.3):
            continue
        pt = Point(lon, lat)
        for d in depts:
            minx, miny, maxx, maxy = d["bounds"]
            if minx <= lon <= maxx and miny <= lat <= maxy and d["prep"].contains(pt):
                out[i] = d["name"]
                break
    return out


def is_meaningful_intensity(val: Any) -> bool:
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return False
    s = str(val).strip()
    if not s:
        return False
    low = s.lower()
    if low in {"no procesada", "mm", "m.m", "m.m.", "sin dato", "n/a", "-", "no reportada"}:
        return False
    return any(tok in low for tok in ("ii", "iii", "iv", "v", "vi", "vii", "viii", "sentid"))


def fit_gutenberg_richter(mags: np.ndarray, years: float, m_min: float = 4.2, m_max: float = 6.8) -> dict[str, Any]:
    valid = mags[~np.isnan(mags)]
    curve = []
    fit_x = []
    fit_y = []
    for m_step in range(35, 81, 2):
        m = round(m_step / 10.0, 1)
        n_ge = int(np.sum(valid >= m))
        if n_ge == 0:
            continue
        rate = n_ge / years
        log_rate = math.log10(rate)
        curve.append({"m": m, "n": n_ge, "tasa_anual": round(rate, 5), "log10_tasa": round(log_rate, 4)})
        if m_min <= m <= m_max and n_ge >= 5:
            fit_x.append(m)
            fit_y.append(log_rate)

    if len(fit_x) >= 3:
        slope, intercept = np.polyfit(np.array(fit_x), np.array(fit_y), 1)
        b_val = round(float(-slope), 3)
        a_val = round(float(intercept), 3)
    else:
        b_val, a_val = 0.95, 4.5
    return {"a": a_val, "b": b_val, "m_min": m_min, "m_max": m_max, "curva": curve}


def compute_probability_grid(
    df: pd.DataFrame,
    years: float,
    b_value: float,
    depts: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compute 0.5° × 0.5° spatially smoothed empirical Poisson recurrence rates (λ/yr).

    Uses Frankel (1995) Gaussian-smoothed seismicity (σ = 0.58° ≈ 64 km) over the
    observed 2009–2026 catalog. For M >= 6.0, blends observed M >= 6.0 smoothed rate
    with Gutenberg-Richter projection from M >= 4.5 so active fault zones do not
    collapse to artificial zeros.
    """
    lat_edges = np.arange(-28.0, -4.99, 0.5)  # 46 cells: centers -27.75 .. -5.25
    lon_edges = np.arange(-75.0, -51.99, 0.5)  # 46 cells: centers -74.75 .. -52.25
    lat_centers = lat_edges[:-1] + 0.25
    lon_centers = lon_edges[:-1] + 0.25
    n_lat = len(lat_centers)
    n_lon = len(lon_centers)

    # Precompute 2D Gaussian kernel (radius 3 cells = 1.5° ≈ 165 km, sigma = 1.15 cells ≈ 64 km)
    radius = 3
    sigma_cells = 1.15
    kx = np.arange(-radius, radius + 1)
    ky = np.arange(-radius, radius + 1)
    xx, yy = np.meshgrid(kx, ky)
    kernel = np.exp(-(xx**2 + yy**2) / (2.0 * sigma_cells**2))
    kernel /= kernel.sum()

    def smooth_2d(grid: np.ndarray) -> np.ndarray:
        padded = np.pad(grid, radius, mode="constant", constant_values=0.0)
        out = np.zeros_like(grid, dtype=float)
        for dy in range(2 * radius + 1):
            for dx in range(2 * radius + 1):
                w = kernel[dy, dx]
                out += w * padded[dy : dy + n_lat, dx : dx + n_lon]
        return out

    def count_grid(sub: pd.DataFrame) -> np.ndarray:
        if sub.empty:
            return np.zeros((n_lat, n_lon), dtype=float)
        h, _, _ = np.histogram2d(
            sub["latitud_preferida"].to_numpy(),
            sub["longitud_preferida"].to_numpy(),
            bins=[lat_edges, lon_edges],
        )
        return h

    regimes = {
        "todas": df,
        "superficial": df[df["categoria_profundidad_estandar"] == "superficial"],
        "intermedia": df[df["categoria_profundidad_estandar"] == "intermedio"],
        "profunda": df[df["categoria_profundidad_estandar"] == "profundo"],
    }

    # For each regime compute annual rate λ per 0.5°×0.5° cell for M>=4.0, M>=5.0, M>=6.0
    # Store compactly as [lat_idx, lon_idx, lam_m4, lam_m5, lam_m6] only where lam_m4 >= 0.0005
    grids_out: dict[str, list[list[float]]] = {}
    gr_scale_45_to_60 = 10.0 ** (-b_value * (6.0 - 4.5))
    gr_scale_40_to_50 = 10.0 ** (-b_value * (5.0 - 4.0))

    for rname, rdf in regimes.items():
        c40 = smooth_2d(count_grid(rdf[rdf["magnitud_preferida"] >= 4.0])) / years
        c45 = smooth_2d(count_grid(rdf[rdf["magnitud_preferida"] >= 4.5])) / years
        c50 = smooth_2d(count_grid(rdf[rdf["magnitud_preferida"] >= 5.0])) / years
        c60 = smooth_2d(count_grid(rdf[rdf["magnitud_preferida"] >= 6.0])) / years

        # Blend observed M>=5 with GR scaled M>=4 (70/30) and M>=6 with GR scaled M>=4.5 (35/65)
        lam4 = c40
        lam5 = 0.70 * c50 + 0.30 * (c40 * gr_scale_40_to_50)
        lam6 = 0.35 * c60 + 0.65 * (c45 * gr_scale_45_to_60)

        cells = []
        for iy in range(n_lat):
            for ix in range(n_lon):
                l4 = float(lam4[iy, ix])
                l5 = float(lam5[iy, ix])
                l6 = float(lam6[iy, ix])
                if l4 >= 0.001 or l5 >= 0.0004 or l6 >= 0.0001:
                    cells.append([iy, ix, round(l4, 5), round(l5, 5), round(l6, 5)])
        grids_out[rname] = cells

    # Per-department recurrence rates & Poisson probabilities (true Bolivia polygons)
    dept_probs = []
    for d in depts:
        name = d["name"]
        sub = df[df["departamento_bolivia"] == name]
        n4 = int((sub["magnitud_preferida"] >= 4.0).sum())
        n5 = int((sub["magnitud_preferida"] >= 5.0).sum())
        n6 = int((sub["magnitud_preferida"] >= 6.0).sum())
        n5_sup = int(((sub["magnitud_preferida"] >= 5.0) & (sub["categoria_profundidad_estandar"] == "superficial")).sum())
        n4_sup = int(((sub["magnitud_preferida"] >= 4.0) & (sub["categoria_profundidad_estandar"] == "superficial")).sum())

        lam4 = n4 / years
        lam5 = max(n5 / years, (n4 / years) * gr_scale_40_to_50 * 0.5) if n4 > 0 else 0.0
        lam6 = (0.4 * (n6 / years) + 0.6 * ((n4 / years) * (10.0 ** (-b_value * 2.0)))) if (n4 > 0 or n6 > 0) else 0.0
        lam5_sup = max(n5_sup / years, (n4_sup / years) * gr_scale_40_to_50 * 0.45) if n4_sup > 0 else 0.0

        def p_horizon(lam: float, dt: float) -> float:
            raw = (1.0 - math.exp(-lam * dt)) * 100.0
            return min(99.9, round(raw, 1)) if raw > 0.0 else 0.0

        dept_probs.append(
            {
                "codigo": d["code"],
                "departamento": name,
                "total_eventos": int(len(sub)),
                "m4_observados": n4,
                "m5_observados": n5,
                "m6_observados": n6,
                "magnitud_maxima": round(float(sub["magnitud_preferida"].max()), 2) if not sub.empty and sub["magnitud_preferida"].notna().any() else None,
                "tasa_anual_m4": round(lam4, 3),
                "tasa_anual_m5": round(lam5, 3),
                "tasa_anual_m6": round(lam6, 4),
                "prob_1a_m4": p_horizon(lam4, 1.0),
                "prob_5a_m5": p_horizon(lam5, 5.0),
                "prob_10a_m5": p_horizon(lam5, 10.0),
                "prob_30a_m5": p_horizon(lam5, 30.0),
                "prob_10a_m6": p_horizon(lam6, 10.0),
                "prob_30a_m6": p_horizon(lam6, 30.0),
                "prob_10a_m5_superficial": p_horizon(lam5_sup, 10.0),
                "periodo_retorno_m5": round(1.0 / lam5, 1) if lam5 > 0.005 else None,
            }
        )
    dept_probs.sort(key=lambda r: r["prob_10a_m5"], reverse=True)

    return {
        "ventana_anios": round(years, 2),
        "b_value": b_value,
        "paso_grados": 0.5,
        "radio_suavizado_km": 64,
        "lat_centros": [round(float(x), 2) for x in lat_centers],
        "lon_centros": [round(float(x), 2) for x in lon_centers],
        "grillas": grids_out,
        "departamentos": dept_probs,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DL_DIR.mkdir(parents=True, exist_ok=True)

    cons_df = pd.read_parquet(BUNDLES_ROOT / "consolidado" / "data" / "sismos_consolidado.parquet")
    bridge_df = pd.read_parquet(BUNDLES_ROOT / "consolidado" / "data" / "sismos_fuentes_enlace.parquet")
    agencies_df = pd.read_csv(BUNDLES_ROOT / "consolidado" / "classifications" / "agencias_atribucion.csv")
    stations_df = pd.read_parquet(BUNDLES_ROOT / "osc" / "data" / "estaciones_sismicas.parquet")
    pubs_df = pd.read_parquet(BUNDLES_ROOT / "osc" / "data" / "publicaciones_osc.parquet")
    glossary_df = pd.read_parquet(BUNDLES_ROOT / "osc" / "data" / "glosario_sismico.parquet")

    depts = load_bolivia_departments()

    # Enrich with true Bolivia department polygon assignment
    cons_df["anio"] = cons_df["fecha_hora_utc"].str.slice(0, 4).astype(int)
    cons_df["departamento_bolivia"] = assign_departments(
        cons_df["latitud_preferida"].to_numpy(),
        cons_df["longitud_preferida"].to_numpy(),
        depts,
    )
    cons_df["en_bolivia_real"] = cons_df["departamento_bolivia"] != ""

    t_min = pd.to_datetime(cons_df["fecha_hora_utc"].min())
    t_max = pd.to_datetime(cons_df["fecha_hora_utc"].max())
    years_span = max(1.0, (t_max - t_min).total_seconds() / (365.25 * 86400.0))

    # 1. Gutenberg-Richter fits
    gr_quad = fit_gutenberg_richter(cons_df["magnitud_preferida"].to_numpy(dtype=float), years_span)
    gr_bol = fit_gutenberg_richter(
        cons_df.loc[cons_df["en_bolivia_real"], "magnitud_preferida"].to_numpy(dtype=float),
        years_span,
        m_min=4.0,
        m_max=6.4,
    )

    # 2. Build notable events with clean display deduplication (e.g. deep >500km OSC/ISC split)
    felt_mask = cons_df["intensidad_mm_osc"].apply(is_meaningful_intensity)
    notable_mask = (
        (cons_df["magnitud_preferida"] >= 6.0)
        | (cons_df["en_bolivia_real"] & (cons_df["magnitud_preferida"] >= 5.0))
        | (cons_df["en_bolivia_real"] & felt_mask & (cons_df["magnitud_preferida"] >= 3.8))
    )
    notable_raw = cons_df[notable_mask].sort_values(
        by=["magnitud_preferida", "n_fuentes", "fecha_hora_utc"],
        ascending=[False, False, False],
    )

    # Deduplicate near-identical deep events (>500 km) where OSC single-source split from ISC/USGS by >50km depth
    kept_notables = []
    for row in notable_raw.itertuples(index=False):
        ts = datetime.datetime.strptime(row.fecha_hora_utc, "%Y-%m-%d %H:%M:%S").timestamp()
        dup = False
        for prev in kept_notables:
            if abs(ts - prev["_ts"]) <= 60.0:
                if haversine_km(row.latitud_preferida, row.longitud_preferida, prev["lat"], prev["lon"]) <= 85.0:
                    # Merge felt intensity if present on secondary row
                    if is_meaningful_intensity(row.intensidad_mm_osc) and not prev["intensidad"]:
                        prev["intensidad"] = str(row.intensidad_mm_osc).strip()
                    dup = True
                    break
        if dup:
            continue
        kept_notables.append(
            {
                "_ts": ts,
                "id": row.evento_consolidado_id,
                "fecha": row.fecha_hora_utc[:10],
                "hora_utc": row.fecha_hora_utc[11:19],
                "hora_bolivia": row.fecha_hora_bolivia,
                "anio": int(row.anio),
                "region": str(row.region_referencia or "").strip() or (row.departamento_bolivia or "Región Andina"),
                "departamento": row.departamento_bolivia or None,
                "en_bolivia": bool(row.en_bolivia_real),
                "lat": round(float(row.latitud_preferida), 4),
                "lon": round(float(row.longitud_preferida), 4),
                "profundidad": round(float(row.profundidad_preferida_km), 1) if pd.notna(row.profundidad_preferida_km) else None,
                "regimen": DEPTH_LABEL_ES.get(row.categoria_profundidad_estandar, "Sin dato"),
                "magnitud": round(float(row.magnitud_preferida), 2) if pd.notna(row.magnitud_preferida) else None,
                "escala": str(row.tipo_magnitud_preferida or "").strip() or "M",
                "mw": round(float(row.mw_gcmt), 2) if pd.notna(row.mw_gcmt) else None,
                "strike": int(row.strike_1) if pd.notna(row.strike_1) else None,
                "dip": int(row.dip_1) if pd.notna(row.dip_1) else None,
                "rake": int(row.rake_1) if pd.notna(row.rake_1) else None,
                "intensidad": str(row.intensidad_mm_osc).strip() if is_meaningful_intensity(row.intensidad_mm_osc) else "",
                "n_fuentes": int(row.n_fuentes),
                "dispersion_km": round(float(row.max_distancia_epicentral_km), 1) if pd.notna(row.max_distancia_epicentral_km) else 0.0,
                "fuentes": [AGENCY_SHORT.get(c, c.upper()) for c in str(row.fuentes_lista).split(",") if c],
                "fuentes_codigos": [c for c in str(row.fuentes_lista).split(",") if c],
            }
        )

    # Attach per-agency solution breakdown for every notable event from sismos_fuentes_enlace
    notable_ids = {ev["id"] for ev in kept_notables}
    ag_meta = {r["agencia_codigo"]: r for r in agencies_df.to_dict(orient="records")}
    br_sub = bridge_df[bridge_df["evento_consolidado_id"].isin(notable_ids)]
    br_by_ev: dict[str, list[dict[str, Any]]] = {}
    for row in br_sub.itertuples(index=False):
        meta = ag_meta.get(row.agencia_codigo, {})
        url_tpl = str(meta.get("url_evento_plantilla", ""))
        url = url_tpl.replace("{evento_id_agencia}", str(row.evento_id_agencia)) if url_tpl else ""
        br_by_ev.setdefault(row.evento_consolidado_id, []).append(
            {
                "agencia": AGENCY_SHORT.get(row.agencia_codigo, row.agencia_codigo.upper()),
                "institucion": str(meta.get("nombre_institucional", row.agencia_codigo)),
                "codigo_evento": str(row.evento_id_agencia),
                "fecha_utc": str(row.fecha_hora_utc),
                "lat": round(float(row.latitud), 4),
                "lon": round(float(row.longitud), 4),
                "profundidad": round(float(row.profundidad_km), 1) if pd.notna(row.profundidad_km) else None,
                "magnitud": round(float(row.magnitud), 2) if pd.notna(row.magnitud) else None,
                "escala": str(row.tipo_magnitud or ""),
                "distancia_km": round(float(row.distancia_consenso_km), 1),
                "hipocentro_preferido": bool(row.es_hipocentro_preferido),
                "magnitud_preferida": bool(row.es_magnitud_preferida),
                "licencia": str(row.licencia_origen),
                "url": url,
            }
        )

    # Mark top iconic highlights: M>=7.0 in quadrant OR top Bolivian events (M>=6.0 or notable shallow felt)
    for ev in kept_notables:
        ev.pop("_ts", None)
        ev["soluciones"] = br_by_ev.get(ev["id"], [])
        m = ev["magnitud"] or 0.0
        ev["destacado"] = bool(
            (ev["n_fuentes"] >= 2 and (m >= 7.0 or (ev["en_bolivia"] and m >= 6.0) or (ev["en_bolivia"] and ev["regimen"] == "Superficial" and m >= 5.2)))
            or (ev["en_bolivia"] and bool(ev["intensidad"]) and m >= 5.0)
        )

    kept_notables.sort(key=lambda e: (e["fecha"], e["hora_utc"]), reverse=True)
    write_json(OUT_DIR / "notable_events.json", kept_notables)

    # 3. Historical map events (compact array format for fast client-side filtering)
    # Include ALL M>=4.0 in quadrant PLUS all M>=2.8 inside Bolivia true polygon
    hist_mask = (cons_df["magnitud_preferida"] >= 4.0) | (
        cons_df["en_bolivia_real"] & (cons_df["magnitud_preferida"] >= 2.8)
    )
    hist_df = cons_df[hist_mask].sort_values(by="fecha_hora_utc", ascending=False)
    depth_code = {"superficial": 0, "intermedio": 1, "profundo": 2, "sin_dato_numerico": 3}
    # Columns: [id, fecha(YYYY-MM-DD), anio, lat, lon, prof, mag, depth_code, en_bolivia(0/1), n_fuentes, region, dept]
    hist_rows = []
    for r in hist_df.itertuples(index=False):
        hist_rows.append(
            [
                r.evento_consolidado_id,
                r.fecha_hora_utc[:10],
                int(r.anio),
                round(float(r.latitud_preferida), 3),
                round(float(r.longitud_preferida), 3),
                round(float(r.profundidad_preferida_km), 1) if pd.notna(r.profundidad_preferida_km) else None,
                round(float(r.magnitud_preferida), 2) if pd.notna(r.magnitud_preferida) else None,
                depth_code.get(r.categoria_profundidad_estandar, 3),
                1 if r.en_bolivia_real else 0,
                int(r.n_fuentes),
                str(r.region_referencia or "")[:64],
                str(r.departamento_bolivia or ""),
            ]
        )
    write_json(
        OUT_DIR / "historical_events.json",
        {
            "total_catalogo": int(len(cons_df)),
            "total_mapa": len(hist_rows),
            "criterio": "Todos los sismos con magnitud >= 4.0 en el cuadrante y >= 2.8 en territorio boliviano (2009–2026).",
            "campos": ["id", "fecha", "anio", "lat", "lon", "prof", "mag", "regimen", "bolivia", "fuentes", "region", "departamento"],
            "eventos": hist_rows,
        },
    )

    # 4. Probability grid & per-department recurrence
    prob_data = compute_probability_grid(cons_df, years_span, gr_quad["b"], depts)
    write_json(OUT_DIR / "probability_grid.json", prob_data)

    # 5. Summary JSON (KPIs, yearly series, magnitude/depth histograms, agencies, GR curve)
    yearly = []
    for yr, grp in cons_df.groupby("anio"):
        yearly.append(
            {
                "anio": int(yr),
                "total": int(len(grp)),
                "bolivia": int(grp["en_bolivia_real"].sum()),
                "triangulados": int((grp["n_fuentes"] >= 2).sum()),
                "superficial": int((grp["categoria_profundidad_estandar"] == "superficial").sum()),
                "intermedio": int((grp["categoria_profundidad_estandar"] == "intermedio").sum()),
                "profundo": int((grp["categoria_profundidad_estandar"] == "profundo").sum()),
                "m5_plus": int((grp["magnitud_preferida"] >= 5.0).sum()),
                "m6_plus": int((grp["magnitud_preferida"] >= 6.0).sum()),
                "max_mag": round(float(grp["magnitud_preferida"].max()), 2) if grp["magnitud_preferida"].notna().any() else None,
            }
        )
    yearly.sort(key=lambda x: x["anio"])

    mag_bins = [
        ("< 3.0", lambda s: s < 3.0),
        ("3.0–3.9", lambda s: (s >= 3.0) & (s < 4.0)),
        ("4.0–4.9", lambda s: (s >= 4.0) & (s < 5.0)),
        ("5.0–5.9", lambda s: (s >= 5.0) & (s < 6.0)),
        ("6.0–6.9", lambda s: (s >= 6.0) & (s < 7.0)),
        ("7.0+", lambda s: s >= 7.0),
    ]
    mag_dist = []
    for label, fn in mag_bins:
        mag_dist.append(
            {
                "rango": label,
                "cuadrante": int(fn(cons_df["magnitud_preferida"]).sum()),
                "bolivia": int(fn(cons_df.loc[cons_df["en_bolivia_real"], "magnitud_preferida"]).sum()),
            }
        )

    depth_dist = []
    for code, label in [("superficial", "Superficial (<70 km)"), ("intermedio", "Intermedia (70–300 km)"), ("profundo", "Profunda (>=300 km)")]:
        depth_dist.append(
            {
                "regimen": label,
                "clave": code,
                "cuadrante": int((cons_df["categoria_profundidad_estandar"] == code).sum()),
                "bolivia": int(((cons_df["categoria_profundidad_estandar"] == code) & cons_df["en_bolivia_real"]).sum()),
            }
        )

    # Agency breakdown (friendly Spanish labels + optional read-only sync status)
    sync_status = load_sync_status()
    sync_sources = sync_status.get("sources", {})
    if not isinstance(sync_sources, dict):
        sync_sources = {}

    br_counts = bridge_df.groupby("agencia_codigo").size().to_dict()
    br_latest: dict[str, str] = {}
    if not bridge_df.empty and "fecha_hora_utc" in bridge_df.columns:
        valid_dates = bridge_df.dropna(subset=["fecha_hora_utc"])
        if not valid_dates.empty:
            br_latest = (
                valid_dates.groupby("agencia_codigo")["fecha_hora_utc"]
                .max()
                .astype(str)
                .str.slice(0, 10)
                .to_dict()
            )

    ag_list = []
    for r in agencies_df.to_dict(orient="records"):
        code = r["agencia_codigo"]
        raw_status = r["estado_extraccion"]
        src_info = sync_sources.get(code, {})
        is_delayed = (
            raw_status == "active"
            and isinstance(src_info, dict)
            and src_info.get("status") == "failed"
        )
        if is_delayed:
            estado = "Con retraso"
            con_retraso = True
            aviso = "Temporalmente sin respuesta; se reintegrará automáticamente al restablecerse."
        else:
            estado = AGENCY_STATUS_ES.get(raw_status, "Activa")
            con_retraso = False
            aviso = ""

        ag_list.append(
            {
                "codigo": code,
                "nombre": AGENCY_LABELS.get(code, r["nombre_institucional"]),
                "nombre_corto": AGENCY_SHORT.get(code, code.upper()),
                "pais": r["pais_o_region"],
                "licencia": r["licencia_spdx"],
                "estado": estado,
                "con_retraso": con_retraso,
                "aviso": aviso,
                "ultimo_dato": br_latest.get(code, ""),
                "registros": int(br_counts.get(code, 0)),
                "portal": r["url_portal"],
                "atribucion": r["atribucion_oficial"],
            }
        )
    ag_list.sort(key=lambda a: a["registros"], reverse=True)
    agencias_con_retraso = [a["nombre_corto"] for a in ag_list if a["con_retraso"]]

    bol_df = cons_df[cons_df["en_bolivia_real"]]
    tri_count = int((cons_df["n_fuentes"] >= 2).sum())
    summary = {
        "actualizado_hasta": str(cons_df["fecha_hora_utc"].max())[:10],
        "periodo_inicio": str(cons_df["fecha_hora_utc"].min())[:10],
        "periodo_fin": str(cons_df["fecha_hora_utc"].max())[:10],
        "kpis": {
            "eventos_unicos": int(len(cons_df)),
            "eventos_bolivia": int(len(bol_df)),
            "eventos_triangulados": tri_count,
            "porcentaje_triangulados": round(100.0 * tri_count / max(len(cons_df), 1), 1),
            "sismos_importantes": int((cons_df["magnitud_preferida"] >= 6.0).sum()),
            "sismos_m7": int((cons_df["magnitud_preferida"] >= 7.0).sum()),
            "magnitud_maxima": round(float(cons_df["magnitud_preferida"].max()), 2),
            "magnitud_maxima_bolivia": round(float(bol_df["magnitud_preferida"].max()), 2),
            "con_mecanismo_focal": int(cons_df["mw_gcmt"].notna().sum()),
            "agencias": len(ag_list),
            "estaciones_bolivia": int(len(stations_df)),
        },
        "anual": yearly,
        "magnitudes": mag_dist,
        "profundidades": depth_dist,
        "agencias": ag_list,
        "agencias_con_retraso": agencias_con_retraso,
        "gutenberg_richter": {"cuadrante": gr_quad, "bolivia": gr_bol},
    }
    write_json(OUT_DIR / "summary.json", summary)

    # 6. Territory JSON (9 departments + 17 stations + Nazca slab E–W cross-section)
    dept_prob_map = {d["departamento"]: d for d in prob_data["departamentos"]}
    dept_cards = []
    for d in depts:
        name = d["name"]
        sub = cons_df[cons_df["departamento_bolivia"] == name]
        sup = int((sub["categoria_profundidad_estandar"] == "superficial").sum())
        inter = int((sub["categoria_profundidad_estandar"] == "intermedio").sum())
        prof = int((sub["categoria_profundidad_estandar"] == "profundo").sum())
        top_ev = (
            sub.sort_values(by=["magnitud_preferida", "n_fuentes"], ascending=[False, False])
            .head(3)
            .to_dict(orient="records")
        )
        dp = dept_prob_map.get(name, {})
        dept_cards.append(
            {
                "codigo": d["code"],
                "departamento": name,
                "cx": d["cx"],
                "cy": d["cy"],
                "total": int(len(sub)),
                "m4_plus": int((sub["magnitud_preferida"] >= 4.0).sum()),
                "m5_plus": int((sub["magnitud_preferida"] >= 5.0).sum()),
                "recientes_3a": int((sub["anio"] >= 2024).sum()),
                "superficial": sup,
                "intermedio": inter,
                "profundo": prof,
                "profundidad_mediana": round(float(sub["profundidad_preferida_km"].median()), 1) if sub["profundidad_preferida_km"].notna().any() else None,
                "magnitud_maxima": round(float(sub["magnitud_preferida"].max()), 2) if sub["magnitud_preferida"].notna().any() else None,
                "prob_10a_m5": dp.get("prob_10a_m5", 0.0),
                "prob_10a_m5_superficial": dp.get("prob_10a_m5_superficial", 0.0),
                "periodo_retorno_m5": dp.get("periodo_retorno_m5"),
                "destacados": [
                    {
                        "fecha": str(e["fecha_hora_utc"])[:10],
                        "magnitud": round(float(e["magnitud_preferida"]), 2) if pd.notna(e["magnitud_preferida"]) else None,
                        "profundidad": round(float(e["profundidad_preferida_km"]), 1) if pd.notna(e["profundidad_preferida_km"]) else None,
                        "region": str(e["region_referencia"] or name),
                    }
                    for e in top_ev
                ],
            }
        )
    dept_cards.sort(key=lambda x: x["total"], reverse=True)

    st_lats = stations_df["latitud"].fillna(0.0).to_numpy(dtype=float)
    st_lons = stations_df["longitud"].fillna(0.0).to_numpy(dtype=float)
    st_depts = assign_departments(st_lats, st_lons, depts)
    stations_out = []
    for idx_s, r in enumerate(stations_df.to_dict(orient="records")):
        stations_out.append(
            {
                "codigo": str(r.get("codigo_estacion", "")),
                "nombre": str(r.get("region", "") or r.get("codigo_estacion", "")),
                "departamento": st_depts[idx_s] or "Bolivia",
                "municipio": str(r.get("transmision", "") or "Red permanente"),
                "lat": round(float(r["latitud"]), 4) if pd.notna(r.get("latitud")) else None,
                "lon": round(float(r["longitud"]), 4) if pd.notna(r.get("longitud")) else None,
                "red": "Observatorio San Calixto",
                "sensores": str(r.get("tipo_sensor", "Sismómetro")),
            }
        )

    # E–W cross-section along Bolivia latitude band (-22.9 to -9.7) for M>=3.8 with depth
    slab_df = cons_df[
        (cons_df["latitud_preferida"].between(-22.9, -9.7))
        & (cons_df["profundidad_preferida_km"].notna())
        & (cons_df["magnitud_preferida"] >= 4.0)
    ].copy()
    if len(slab_df) > 2500:
        # Keep all M>=5.0 plus deterministic sample of M 4.0–4.9
        big = slab_df[slab_df["magnitud_preferida"] >= 5.0]
        rest = slab_df[slab_df["magnitud_preferida"] < 5.0].iloc[:: max(1, len(slab_df) // 2000)]
        slab_df = pd.concat([big, rest], ignore_index=True)
    slab_points = [
        [
            round(float(r.longitud_preferida), 3),
            round(float(r.profundidad_preferida_km), 1),
            round(float(r.magnitud_preferida), 2),
            1 if r.en_bolivia_real else 0,
            round(float(r.latitud_preferida), 2),
        ]
        for r in slab_df.itertuples(index=False)
    ]

    write_json(
        OUT_DIR / "territory.json",
        {
            "departamentos": dept_cards,
            "estaciones": stations_out,
            "perfil_subduccion": {
                "campos": ["lon", "profundidad", "magnitud", "bolivia", "lat"],
                "puntos": slab_points,
            },
        },
    )

    # 7. Clean thematic CSV downloads & explorer JSON for /datos/
    bol_clean = bol_df[
        [
            "fecha_hora_utc",
            "fecha_hora_bolivia",
            "departamento_bolivia",
            "region_referencia",
            "latitud_preferida",
            "longitud_preferida",
            "profundidad_preferida_km",
            "magnitud_preferida",
            "tipo_magnitud_preferida",
            "mw_gcmt",
            "n_fuentes",
            "fuentes_lista",
            "licencias_involucradas",
        ]
    ].rename(
        columns={
            "fecha_hora_utc": "Fecha UTC",
            "fecha_hora_bolivia": "Fecha Bolivia",
            "departamento_bolivia": "Departamento",
            "region_referencia": "Región",
            "latitud_preferida": "Latitud",
            "longitud_preferida": "Longitud",
            "profundidad_preferida_km": "Profundidad (km)",
            "magnitud_preferida": "Magnitud",
            "tipo_magnitud_preferida": "Escala",
            "mw_gcmt": "Magnitud de momento",
            "n_fuentes": "Agencias",
            "fuentes_lista": "Fuentes",
            "licencias_involucradas": "Licencias",
        }
    )
    bol_clean.to_csv(DL_DIR / "sismos_bolivia.csv", index=False, encoding="utf-8", lineterminator="\n")

    not_dl = pd.DataFrame(
        [
            {
                "Fecha": e["fecha"],
                "Hora UTC": e["hora_utc"],
                "Departamento": e["departamento"] or "Frontera / Región",
                "Región": e["region"],
                "Latitud": e["lat"],
                "Longitud": e["lon"],
                "Profundidad (km)": e["profundidad"],
                "Régimen": e["regimen"],
                "Magnitud": e["magnitud"],
                "Escala": e["escala"],
                "Intensidad": e["intensidad"],
                "Agencias": e["n_fuentes"],
                "Fuentes": ", ".join(e["fuentes"]),
            }
            for e in kept_notables
        ]
    )
    not_dl.to_csv(DL_DIR / "sismos_importantes.csv", index=False, encoding="utf-8", lineterminator="\n")

    pd.DataFrame(stations_out).rename(
        columns={
            "codigo": "Código",
            "nombre": "Estación",
            "departamento": "Departamento",
            "municipio": "Municipio",
            "lat": "Latitud",
            "lon": "Longitud",
            "red": "Red",
            "sensores": "Instrumentación",
        }
    ).to_csv(DL_DIR / "estaciones_sismicas.csv", index=False, encoding="utf-8", lineterminator="\n")

    pubs_clean = []
    for r in pubs_df.to_dict(orient="records"):
        pubs_clean.append(
            {
                "titulo": str(r.get("titulo", "")),
                "tipo": str(r.get("tipo_documento", "")).replace("_", " ").capitalize(),
                "fecha": str(r.get("fecha_publicacion", "") or "")[:10],
                "anio": int(r["anio"]) if pd.notna(r.get("anio")) else None,
                "url": str(r.get("url_pdf", r.get("url", ""))),
            }
        )
    pd.DataFrame(pubs_clean).rename(
        columns={"titulo": "Título", "tipo": "Categoría", "fecha": "Fecha", "anio": "Año", "url": "Enlace"}
    ).to_csv(DL_DIR / "publicaciones_sismicas.csv", index=False, encoding="utf-8", lineterminator="\n")

    # Compact explorer table sample (most recent 2,500 Bolivia events M>=2.5 + all notable events)
    bol_recent = bol_df.sort_values(by="fecha_hora_utc", ascending=False).head(2500)
    explorer_bol = [
        {
            "fecha": r.fecha_hora_utc[:10],
            "hora": r.fecha_hora_bolivia[11:16],
            "departamento": r.departamento_bolivia,
            "region": str(r.region_referencia or r.departamento_bolivia),
            "magnitud": round(float(r.magnitud_preferida), 2) if pd.notna(r.magnitud_preferida) else None,
            "escala": str(r.tipo_magnitud_preferida or "M"),
            "profundidad": round(float(r.profundidad_preferida_km), 1) if pd.notna(r.profundidad_preferida_km) else None,
            "regimen": DEPTH_LABEL_ES.get(r.categoria_profundidad_estandar, "Sin dato"),
            "agencias": int(r.n_fuentes),
            "fuentes": ", ".join(AGENCY_SHORT.get(c, c.upper()) for c in str(r.fuentes_lista).split(",") if c),
        }
        for r in bol_recent.itertuples(index=False)
    ]

    write_json(
        OUT_DIR / "explorer_catalog.json",
        {
            "conjuntos": [
                {
                    "id": "bolivia",
                    "nombre": "Bolivia",
                    "descripcion": "Eventos sísmicos registrados dentro del territorio nacional (2009–2026), triangulados entre agencias nacionales e internacionales.",
                    "total": int(len(bol_df)),
                    "descarga": "data/downloads/sismos_bolivia.csv",
                },
                {
                    "id": "importantes",
                    "nombre": "Importantes",
                    "descripcion": "Sismos de magnitud mayor o igual a 6.0 en la región andino-amazónica y eventos destacados o sentidos en Bolivia.",
                    "total": len(kept_notables),
                    "descarga": "data/downloads/sismos_importantes.csv",
                },
                {
                    "id": "estaciones",
                    "nombre": "Estaciones",
                    "descripcion": "Red nacional de estaciones sismológicas del Observatorio San Calixto.",
                    "total": len(stations_out),
                    "descarga": "data/downloads/estaciones_sismicas.csv",
                },
                {
                    "id": "publicaciones",
                    "nombre": "Publicaciones",
                    "descripcion": "Boletines mensuales, informes sísmicos y reportes anuales publicados por el Observatorio San Calixto.",
                    "total": len(pubs_clean),
                    "descarga": "data/downloads/publicaciones_sismicas.csv",
                },
            ],
            "bolivia": explorer_bol,
            "publicaciones": pubs_clean,
        },
    )

    # 8. Search index (notables + 9 departments + 17 stations + 72 glossary terms)
    search_items = []
    for e in kept_notables[:180]:
        search_items.append(
            {
                "tipo": "Sismo",
                "titulo": f"M {e['magnitud']} — {e['region']} ({e['fecha']})",
                "subtitulo": f"{e['regimen']} ({e['profundidad']} km) · {e['n_fuentes']} agencias",
                "ruta": f"mapa/?evento={e['id']}",
            }
        )
    for d in dept_cards:
        search_items.append(
            {
                "tipo": "Departamento",
                "titulo": d["departamento"],
                "subtitulo": f"{d['total']:,} sismos · Máx. M {d['magnitud_maxima']} · Prob. 10 años M≥5: {d['prob_10a_m5']}%",
                "ruta": f"territorio/?depto={d['codigo']}",
            }
        )
    for s in stations_out:
        search_items.append(
            {
                "tipo": "Estación",
                "titulo": f"{s['nombre']} ({s['codigo']})",
                "subtitulo": f"{s['departamento']} · {s['municipio']}",
                "ruta": "territorio/",
            }
        )
    for g in glossary_df.to_dict(orient="records"):
        term = str(g.get("termino", "")).strip()
        defn = str(g.get("definicion", "")).strip()
        if term:
            search_items.append(
                {
                    "tipo": "Glosario",
                    "titulo": term,
                    "subtitulo": defn[:150] + ("…" if len(defn) > 150 else ""),
                    "ruta": "probabilidad/",
                }
            )
    write_json(OUT_DIR / "search_index.json", search_items)

    print(
        f"[sync_data] OK -> {OUT_DIR}: total={len(cons_df):,}, bolivia_real={len(bol_df):,}, "
        f"notables={len(kept_notables)}, mapa={len(hist_rows):,}, b_quad={gr_quad['b']}, b_bol={gr_bol['b']}"
    )


if __name__ == "__main__":
    main()
