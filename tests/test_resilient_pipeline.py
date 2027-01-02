#!/usr/bin/env python3
"""Pruebas automatizadas del pipeline resiliente de extracción, re-triangulación y workflows."""
from __future__ import annotations

import datetime
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pandas as pd
import pytest
import requests
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from pipelines import consolidate, extract_open_sources, render_sync_summary


FDSN_HEADER = (
    "#EventID|Time|Latitude|Longitude|Depth/km|Author|Catalog|Contributor|"
    "ContributorID|MagType|Magnitude|MagAuthor|EventLocationName|EventType"
)


def _make_fdsn_text(rows: list[tuple[Any, ...]]) -> str:
    lines = [FDSN_HEADER]
    for row in rows:
        lines.append("|".join(str(x) for x in row))
    return "\n".join(lines) + "\n"


def _make_response(status_code: int = 200, text: str = "") -> requests.Response:
    resp = requests.Response()
    resp.status_code = status_code
    resp._content = text.encode("utf-8")
    resp.encoding = "utf-8"
    return resp


def _seed_source_bundle(
    bundles_root: Path,
    slug: str,
    rows: list[dict[str, Any]],
    *,
    generated_at: str = "2026-10-01T00:00:00Z",
    log_date: str = "2026-10-01",
) -> Path:
    df = pd.DataFrame(rows, columns=extract_open_sources.FDSN_COLUMNS)
    extract_open_sources.save_and_build_bundle(
        slug,
        df,
        generated_at=generated_at,
        log_date=log_date,
        bundles_root=bundles_root,
    )
    return bundles_root / slug


def _sample_record(
    slug: str,
    event_id: str,
    fecha_hora_utc: str,
    lat: float,
    lon: float,
    depth: float,
    mag: float,
    mag_type: str = "mb",
    region: str = "Cochabamba, Bolivia",
) -> dict[str, Any]:
    spec = extract_open_sources.SOURCE_SPECS[slug]
    return {
        "agencia_codigo": slug,
        "evento_id_agencia": event_id,
        "fecha_hora_utc": fecha_hora_utc,
        "latitud": lat,
        "longitud": lon,
        "profundidad_km": depth,
        "magnitud": mag,
        "tipo_magnitud": mag_type,
        "autor_solucion": slug.upper(),
        "catalogo_origen": slug.upper(),
        "contribuyente_original": slug.upper(),
        "id_contribuyente": event_id,
        "region_texto": region,
        "tipo_evento": "earthquake",
        "url_evento": extract_open_sources._event_url(slug, event_id),
        "licencia_origen": spec.license_spdx,
        "atribucion_texto": spec.attribution_text,
        "capturado_en": "2026-10-01T00:00:00Z",
    }


def _snapshot_tree_bytes(root: Path) -> dict[str, bytes]:
    return {
        str(p.relative_to(root)): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def test_1_gfz_connect_timeout_isolation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test 1: GFZ ConnectTimeoutError no afecta a USGS/EMSC ni modifica bundles/gfz."""
    bundles_root = tmp_path / "bundles"
    status_file = tmp_path / "pipelines" / "sync_status.json"
    now_utc = datetime.datetime(2026, 12, 20, 12, 0, 0, tzinfo=datetime.timezone.utc)

    # Sembrar bundle preexistente de GFZ y capturar hash/bytes exactos de todo su árbol
    gfz_dir = _seed_source_bundle(
        bundles_root,
        "gfz",
        [
            _sample_record(
                "gfz",
                "gfz2026old01",
                "2026-12-01 05:00:00",
                -17.4,
                -66.2,
                15.0,
                4.2,
                "Mw",
            )
        ],
    )
    gfz_before = _snapshot_tree_bytes(gfz_dir)

    usgs_text = _make_fdsn_text(
        [
            (
                "us7000test01",
                "2026-12-19T10:15:00.000",
                -18.12,
                -67.45,
                25.0,
                "us",
                "us",
                "us",
                "us7000test01",
                "mb",
                4.4,
                "us",
                "Oruro, Bolivia",
                "earthquake",
            )
        ]
    )
    emsc_text = _make_fdsn_text(
        [
            (
                "emsc2026test01",
                "2026-12-19T10:15:04.000",
                -18.14,
                -67.42,
                24.0,
                "EMSC",
                "EMSC",
                "EMSC",
                "emsc2026test01",
                "mb",
                4.3,
                "EMSC",
                "Oruro, Bolivia",
                "earthquake",
            )
        ]
    )

    monkeypatch.setattr(extract_open_sources.time, "sleep", lambda _s: None)

    def fake_session_get(self: requests.Session, url: str, **kwargs: Any) -> requests.Response:
        if "geofon.gfz.de" in url:
            raise requests.exceptions.ConnectTimeout("Connection to geofon.gfz.de timed out (connect timeout=15)")
        if "earthquake.usgs.gov" in url:
            return _make_response(200, usgs_text)
        if "seismicportal.eu" in url:
            return _make_response(200, emsc_text)
        raise AssertionError(f"Unexpected URL requested: {url}")

    monkeypatch.setattr(requests.Session, "get", fake_session_get)

    exit_code, report = extract_open_sources.run_extraction(
        sources="usgs,emsc,gfz",
        mode="incremental",
        start_year=2009,
        workers=3,
        connect_timeout=5.0,
        read_timeout=10.0,
        retries=2,
        status_file=status_file,
        bundles_root=bundles_root,
        now_utc=now_utc,
    )

    assert exit_code == 2
    assert report["overall_status"] == "partial_failure"
    assert report["sources_succeeded"] == ["usgs", "emsc"]
    assert report["sources_failed"] == ["gfz"]

    # Bundles exitosos escritos en disco
    usgs_res = extract_open_sources.SOURCE_SPECS["usgs"].resource_name
    emsc_res = extract_open_sources.SOURCE_SPECS["emsc"].resource_name
    usgs_df = pd.read_parquet(bundles_root / "usgs" / "data" / f"{usgs_res}.parquet")
    emsc_df = pd.read_parquet(bundles_root / "emsc" / "data" / f"{emsc_res}.parquet")
    assert list(usgs_df["evento_id_agencia"]) == ["us7000test01"]
    assert list(emsc_df["evento_id_agencia"]) == ["emsc2026test01"]

    # Bundle GFZ intacto byte a byte (sin archivos temporales residuales)
    gfz_after = _snapshot_tree_bytes(gfz_dir)
    assert gfz_after == gfz_before

    # Archivo sync_status.json escrito con LF y estructura esperada
    raw_status = status_file.read_bytes()
    assert b"\r\n" not in raw_status
    disk_status = json.loads(raw_status.decode("utf-8"))
    assert disk_status["overall_status"] == "partial_failure"
    gfz_info = disk_status["sources"]["gfz"]
    assert gfz_info["status"] == "failed"
    assert gfz_info["error_category"] == "network_timeout"
    assert gfz_info["consecutive_failures"] == 1
    assert gfz_info["stale_since_utc"] == "2026-12-20T12:00:00Z"
    assert gfz_info["recovered_from_outage"] is False


def test_2_long_outage_watermark_catchup_and_chunking(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test 2: Catch-up por watermark tras caídas de 80 días (~94d) y >365 días con chunking."""
    bundles_root = tmp_path / "bundles"
    now_utc = datetime.datetime(2026, 12, 20, 12, 0, 0, tzinfo=datetime.timezone.utc)
    monkeypatch.setattr(extract_open_sources.time, "sleep", lambda _s: None)
    gfz_res = extract_open_sources.SOURCE_SPECS["gfz"].resource_name

    # Caso A: último evento hace 80 días -> starttime debe iniciar en last_event - 14d (~94d atrás, NO 45d)
    last_80d = now_utc - datetime.timedelta(days=80)
    _seed_source_bundle(
        bundles_root,
        "gfz",
        [
            _sample_record(
                "gfz",
                "gfz2026_80d",
                last_80d.strftime("%Y-%m-%d %H:%M:%S"),
                -17.2,
                -66.1,
                20.0,
                4.1,
                "Mw",
            )
        ],
    )

    captured_80d: list[tuple[str, str]] = []

    def fake_get_80d(url: str, *, params: dict[str, Any] | None = None, **kwargs: Any) -> requests.Response:
        assert params is not None
        captured_80d.append((str(params["starttime"]), str(params["endtime"])))
        return _make_response(204, "")

    monkeypatch.setattr(extract_open_sources, "_http_get", fake_get_80d)

    gfz_csv = bundles_root / "gfz" / "data" / f"{gfz_res}.csv"
    df_80, meta_80 = extract_open_sources.extract_fdsn_source(
        "gfz",
        start_year=2009,
        end_dt=now_utc,
        mode="incremental",
        existing_csv=gfz_csv,
        captured_at="2026-12-20T12:00:00Z",
    )
    assert len(df_80) == 1
    assert len(captured_80d) == 1
    expected_start_80 = (last_80d - datetime.timedelta(days=14)).strftime("%Y-%m-%d")
    naive_45d_start = (now_utc - datetime.timedelta(days=45)).strftime("%Y-%m-%d")
    assert captured_80d[0][0] == expected_start_80
    assert captured_80d[0][0] < naive_45d_start
    assert meta_80["window_start"] == expected_start_80

    # Caso B: último evento hace 500 días -> debe dividirse en chunks <= 365 días contiguos
    last_500d = now_utc - datetime.timedelta(days=500)
    _seed_source_bundle(
        bundles_root,
        "gfz",
        [
            _sample_record(
                "gfz",
                "gfz2025_500d",
                last_500d.strftime("%Y-%m-%d %H:%M:%S"),
                -17.2,
                -66.1,
                20.0,
                4.1,
                "Mw",
            )
        ],
    )

    captured_500d: list[tuple[str, str]] = []

    def fake_get_500d(url: str, *, params: dict[str, Any] | None = None, **kwargs: Any) -> requests.Response:
        assert params is not None
        captured_500d.append((str(params["starttime"]), str(params["endtime"])))
        return _make_response(204, "")

    monkeypatch.setattr(extract_open_sources, "_http_get", fake_get_500d)

    _, meta_500 = extract_open_sources.extract_fdsn_source(
        "gfz",
        start_year=2009,
        end_dt=now_utc,
        mode="incremental",
        existing_csv=gfz_csv,
        captured_at="2026-12-20T12:00:00Z",
    )
    expected_start_500 = (last_500d - datetime.timedelta(days=14)).strftime("%Y-%m-%d")
    expected_end_500 = (now_utc + datetime.timedelta(days=1)).strftime("%Y-%m-%d")

    assert len(captured_500d) >= 2
    assert captured_500d[0][0] == expected_start_500
    assert captured_500d[-1][1] == expected_end_500
    assert meta_500["chunks"] == len(captured_500d)

    for idx, (w_s, w_e) in enumerate(captured_500d):
        d_s = datetime.date.fromisoformat(w_s)
        d_e = datetime.date.fromisoformat(w_e)
        assert 0 < (d_e - d_s).days <= 365
        if idx > 0:
            assert w_s == captured_500d[idx - 1][1]


def test_3_gfz_recovery_and_full_retriangulation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test 3: Consolidación sin GFZ (EMSC M 4.5) seguida de retorno de GFZ (M 4.8 Mw) y re-triangulación."""
    bundles_root = tmp_path / "bundles"
    status_file = tmp_path / "pipelines" / "sync_status.json"
    monkeypatch.setattr(extract_open_sources.time, "sleep", lambda _s: None)

    # Sembrar un evento antiguo compartido en EMSC y GFZ para que ambos bundles existan antes del corte
    _seed_source_bundle(
        bundles_root,
        "emsc",
        [_sample_record("emsc", "emsc_base_1", "2026-11-15 08:00:00", -16.5, -68.1, 30.0, 4.0, "mb")],
    )
    _seed_source_bundle(
        bundles_root,
        "gfz",
        [_sample_record("gfz", "gfz_base_1", "2026-11-15 08:00:02", -16.51, -68.11, 31.0, 4.1, "Mw")],
    )

    # Paso 1: GFZ cae por ConnectTimeout mientras EMSC publica evento nuevo M 4.5
    emsc_new_text = _make_fdsn_text(
        [
            (
                "emsc_new_event",
                "2026-12-20T10:00:00.000",
                -17.5000,
                -66.1500,
                15.0,
                "EMSC",
                "EMSC",
                "EMSC",
                "emsc_new_event",
                "mb",
                4.5,
                "EMSC",
                "Cochabamba, Bolivia",
                "earthquake",
            )
        ]
    )

    def fake_get_outage(self: requests.Session, url: str, **kwargs: Any) -> requests.Response:
        if "geofon.gfz.de" in url:
            raise requests.exceptions.ConnectTimeout("GEOFON unreachable")
        if "seismicportal.eu" in url:
            return _make_response(200, emsc_new_text)
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr(requests.Session, "get", fake_get_outage)

    rc_outage, _ = extract_open_sources.run_extraction(
        sources="emsc,gfz",
        mode="incremental",
        workers=2,
        retries=1,
        status_file=status_file,
        bundles_root=bundles_root,
        now_utc=datetime.datetime(2026, 12, 20, 11, 0, 0, tzinfo=datetime.timezone.utc),
    )
    assert rc_outage == 2

    # Paso 2: Consolidar durante la caída de GFZ -> el evento nuevo queda con 1 agencia (EMSC, M 4.5)
    cons_before, bridge_before = consolidate.run_consolidation(
        status_file=status_file,
        bundle_root=bundles_root,
    )
    emsc_links_before = bridge_before[bridge_before["evento_id_agencia"] == "emsc_new_event"]
    assert len(emsc_links_before) == 1
    ev_id_before = emsc_links_before.iloc[0]["evento_consolidado_id"]
    ev_row_before = cons_before[cons_before["evento_consolidado_id"] == ev_id_before].iloc[0]
    assert int(ev_row_before["n_fuentes"]) == 1
    assert float(ev_row_before["magnitud_preferida"]) == pytest.approx(4.5)
    assert ev_row_before["agencia_magnitud_preferida"] == "emsc"

    # Paso 3: GFZ vuelve con el mismo evento (+6 s, ~7.7 km, M 4.8 Mw)
    gfz_recovered_text = _make_fdsn_text(
        [
            (
                "gfz_new_event",
                "2026-12-20T10:00:06.000",
                -17.5500,
                -66.1000,
                18.0,
                "GFZ",
                "GFZ",
                "GFZ",
                "gfz_new_event",
                "Mw",
                4.8,
                "GFZ",
                "Cochabamba, Bolivia",
                "earthquake",
            )
        ]
    )

    def fake_get_recovered(self: requests.Session, url: str, **kwargs: Any) -> requests.Response:
        if "geofon.gfz.de" in url:
            return _make_response(200, gfz_recovered_text)
        if "seismicportal.eu" in url:
            return _make_response(200, emsc_new_text)
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr(requests.Session, "get", fake_get_recovered)

    rc_recovered, report_recovered = extract_open_sources.run_extraction(
        sources="emsc,gfz",
        mode="incremental",
        workers=2,
        retries=1,
        status_file=status_file,
        bundles_root=bundles_root,
        now_utc=datetime.datetime(2026, 12, 20, 16, 0, 0, tzinfo=datetime.timezone.utc),
    )
    assert rc_recovered == 0
    assert report_recovered["overall_status"] == "ok"
    assert report_recovered["sources"]["gfz"]["recovered_from_outage"] is True
    assert report_recovered["sources"]["gfz"]["consecutive_failures"] == 0
    assert report_recovered["sources"]["gfz"]["stale_since_utc"] is None

    # Paso 4: Re-consolidar y validar re-triangulación completa + métricas en sync_status.json
    cons_after, bridge_after = consolidate.run_consolidation(
        status_file=status_file,
        bundle_root=bundles_root,
    )
    emsc_links_after = bridge_after[bridge_after["evento_id_agencia"] == "emsc_new_event"]
    assert len(emsc_links_after) == 1
    ev_id_after = emsc_links_after.iloc[0]["evento_consolidado_id"]
    ev_row_after = cons_after[cons_after["evento_consolidado_id"] == ev_id_after].iloc[0]

    assert int(ev_row_after["n_fuentes"]) == 2
    assert ev_row_after["fuentes_lista"] == "emsc,gfz"
    assert float(ev_row_after["magnitud_preferida"]) == pytest.approx(4.8)
    assert ev_row_after["agencia_magnitud_preferida"] == "gfz"

    gfz_link_after = bridge_after[
        (bridge_after["evento_consolidado_id"] == ev_id_after)
        & (bridge_after["agencia_codigo"] == "gfz")
        & (bridge_after["evento_id_agencia"] == "gfz_new_event")
    ]
    assert len(gfz_link_after) == 1

    final_status = json.loads(status_file.read_text(encoding="utf-8"))
    assert final_status["sources"]["gfz"]["recovered_from_outage"] is True
    assert final_status["sources"]["gfz"]["consecutive_failures"] == 0
    assert final_status["sources"]["gfz"]["stale_since_utc"] is None

    cons_metrics = final_status["consolidation"]
    assert cons_metrics["events_gained_agencies"] >= 1
    assert cons_metrics["events_upgraded_magnitude"] >= 1
    assert cons_metrics["per_agency_added_links"]["gfz"] >= 1


def test_4_atomic_chunk_failure_does_not_overwrite_bundle(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test 4: Si el chunk 1 tiene éxito y el chunk 2 falla con ReadTimeout, el bundle en disco no cambia."""
    bundles_root = tmp_path / "bundles"
    status_file = tmp_path / "pipelines" / "sync_status.json"
    now_utc = datetime.datetime(2026, 12, 20, 12, 0, 0, tzinfo=datetime.timezone.utc)
    last_500d = now_utc - datetime.timedelta(days=500)

    gfz_dir = _seed_source_bundle(
        bundles_root,
        "gfz",
        [
            _sample_record(
                "gfz",
                "gfz_existing_1",
                last_500d.strftime("%Y-%m-%d %H:%M:%S"),
                -17.0,
                -66.0,
                20.0,
                4.3,
                "Mw",
            )
        ],
    )
    gfz_res = extract_open_sources.SOURCE_SPECS["gfz"].resource_name
    csv_path = gfz_dir / "data" / f"{gfz_res}.csv"
    pq_path = gfz_dir / "data" / f"{gfz_res}.parquet"
    csv_bytes_before = csv_path.read_bytes()
    pq_bytes_before = pq_path.read_bytes()

    monkeypatch.setattr(extract_open_sources.time, "sleep", lambda _s: None)

    chunk1_text = _make_fdsn_text(
        [
            (
                "gfz_chunk1_new",
                "2025-10-01T00:00:00.000",
                -17.1,
                -66.2,
                22.0,
                "GFZ",
                "GFZ",
                "GFZ",
                "gfz_chunk1_new",
                "Mw",
                4.6,
                "GFZ",
                "Bolivia",
                "earthquake",
            )
        ]
    )

    call_count = {"n": 0}

    def fake_http_get(url: str, *, params: dict[str, Any] | None = None, **kwargs: Any) -> requests.Response:
        call_count["n"] += 1
        if call_count["n"] == 1:
            return _make_response(200, chunk1_text)
        raise requests.exceptions.ReadTimeout("Simulated chunk 2 ReadTimeout")

    monkeypatch.setattr(extract_open_sources, "_http_get", fake_http_get)

    exit_code, report = extract_open_sources.run_extraction(
        sources="gfz",
        mode="incremental",
        workers=1,
        retries=1,
        status_file=status_file,
        bundles_root=bundles_root,
        now_utc=now_utc,
    )

    assert call_count["n"] == 2
    assert exit_code == 1
    assert report["overall_status"] == "total_failure"
    assert report["sources"]["gfz"]["status"] == "failed"
    assert report["sources"]["gfz"]["error_category"] == "network_timeout"
    assert csv_path.read_bytes() == csv_bytes_before
    assert pq_path.read_bytes() == pq_bytes_before
    assert not list((gfz_dir / "data").glob("*.tmp"))


def test_5_total_failure_exit_code_and_status(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test 5: Si todas las fuentes solicitadas fallan, retorna exit 1 y overall_status='total_failure'."""
    bundles_root = tmp_path / "bundles"
    status_file = tmp_path / "pipelines" / "sync_status.json"
    monkeypatch.setattr(extract_open_sources.time, "sleep", lambda _s: None)

    def fake_session_get(self: requests.Session, url: str, **kwargs: Any) -> requests.Response:
        if "earthquake.usgs.gov" in url:
            raise requests.exceptions.ConnectTimeout("USGS connect timeout")
        if "seismicportal.eu" in url:
            raise requests.exceptions.ConnectionError("EMSC DNS failure")
        if "geofon.gfz.de" in url:
            resp = _make_response(503, "Service Unavailable")
            return resp
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr(requests.Session, "get", fake_session_get)

    exit_code, report = extract_open_sources.run_extraction(
        sources="usgs,emsc,gfz",
        mode="incremental",
        workers=3,
        retries=1,
        status_file=status_file,
        bundles_root=bundles_root,
        now_utc=datetime.datetime(2026, 12, 20, 12, 0, 0, tzinfo=datetime.timezone.utc),
    )

    assert exit_code == 1
    assert report["overall_status"] == "total_failure"
    assert report["sources_succeeded"] == []
    assert report["sources_failed"] == ["usgs", "emsc", "gfz"]
    assert report["sources"]["usgs"]["error_category"] == "network_timeout"
    assert report["sources"]["emsc"]["error_category"] == "connection_error"
    assert report["sources"]["gfz"]["error_category"] == "http_5xx"

    disk_status = json.loads(status_file.read_text(encoding="utf-8"))
    assert disk_status["overall_status"] == "total_failure"


def test_6_render_sync_summary_partial_and_recovered(tmp_path: Path) -> None:
    """Test 6: render_sync_summary.py genera tabla Markdown válida + ::warning:: / ::notice::."""
    partial_status = {
        "schema_version": "1.0",
        "updated_at_utc": "2026-12-20T12:00:00Z",
        "mode": "incremental",
        "overall_status": "partial_failure",
        "sources_requested": ["usgs", "emsc", "gfz"],
        "sources_succeeded": ["usgs", "emsc"],
        "sources_failed": ["gfz"],
        "sources": {
            "usgs": {
                "status": "ok",
                "error_category": None,
                "error_message": None,
                "last_success_utc": "2026-12-20T12:00:00Z",
                "stale_since_utc": None,
                "consecutive_failures": 0,
                "recovered_from_outage": False,
                "window_start": "2026-11-05",
                "window_end": "2026-12-21",
                "fetched_rows": 12,
                "new_rows": 2,
                "total_rows": 5000,
            },
            "emsc": {
                "status": "ok",
                "error_category": None,
                "error_message": None,
                "last_success_utc": "2026-12-20T12:00:00Z",
                "stale_since_utc": None,
                "consecutive_failures": 0,
                "recovered_from_outage": False,
                "window_start": "2026-11-05",
                "window_end": "2026-12-21",
                "fetched_rows": 18,
                "new_rows": 3,
                "total_rows": 8000,
            },
            "gfz": {
                "status": "failed",
                "error_category": "network_timeout",
                "error_message": "ConnectTimeout: geofon.gfz.de timed out | retry exhausted",
                "last_success_utc": "2026-12-18T16:30:00Z",
                "stale_since_utc": "2026-12-19T04:30:00Z",
                "consecutive_failures": 3,
                "recovered_from_outage": False,
                "window_start": "2026-11-04",
                "window_end": "2026-12-21",
                "fetched_rows": 0,
                "new_rows": 0,
                "total_rows": 4200,
            },
        },
        "consolidation": {
            "prev_unique_events": 25000,
            "new_unique_events": 25004,
            "net_new_events": 4,
            "prev_bridge_links": 54000,
            "new_bridge_links": 54005,
            "net_new_links": 5,
            "events_gained_agencies": 1,
            "events_upgraded_magnitude": 0,
            "per_agency_added_links": {"emsc": 3, "usgs": 2},
            "ran_at_utc": "2026-12-20T12:01:00Z",
        },
    }

    partial_path = tmp_path / "partial_status.json"
    partial_summary = tmp_path / "partial_summary.md"
    partial_path.write_text(json.dumps(partial_status, indent=2), encoding="utf-8")

    env_partial = dict(os.environ)
    env_partial["GITHUB_STEP_SUMMARY"] = str(partial_summary)
    res_partial = subprocess.run(
        [sys.executable, str(REPO_ROOT / "pipelines" / "render_sync_summary.py"), "--status-file", str(partial_path)],
        capture_output=True,
        text=True,
        env=env_partial,
        check=False,
    )
    assert res_partial.returncode == 0
    assert "Parcial — con fuentes caídas" in res_partial.stdout
    assert "| Agencia | Estado | Último éxito |" in res_partial.stdout
    assert "| --- | --- | --- |" in res_partial.stdout
    assert "`network_timeout`" in res_partial.stdout
    assert "::warning " in res_partial.stdout
    assert "gfz" in res_partial.stdout
    assert "::notice " not in res_partial.stdout
    assert partial_summary.is_file()
    summary_md = partial_summary.read_text(encoding="utf-8")
    assert "events_gained_agencies" in summary_md
    assert "retry exhausted" in summary_md

    recovered_status = {
        "schema_version": "1.0",
        "updated_at_utc": "2026-12-21T04:30:00Z",
        "mode": "incremental",
        "overall_status": "ok",
        "sources_requested": ["usgs", "emsc", "gfz"],
        "sources_succeeded": ["usgs", "emsc", "gfz"],
        "sources_failed": [],
        "sources": {
            "usgs": {
                "status": "ok",
                "error_category": None,
                "error_message": None,
                "last_success_utc": "2026-12-21T04:30:00Z",
                "stale_since_utc": None,
                "consecutive_failures": 0,
                "recovered_from_outage": False,
                "window_start": "2026-11-06",
                "window_end": "2026-12-22",
                "fetched_rows": 5,
                "new_rows": 0,
                "total_rows": 5000,
            },
            "emsc": {
                "status": "ok",
                "error_category": None,
                "error_message": None,
                "last_success_utc": "2026-12-21T04:30:00Z",
                "stale_since_utc": None,
                "consecutive_failures": 0,
                "recovered_from_outage": False,
                "window_start": "2026-11-06",
                "window_end": "2026-12-22",
                "fetched_rows": 6,
                "new_rows": 0,
                "total_rows": 8000,
            },
            "gfz": {
                "status": "ok",
                "error_category": None,
                "error_message": None,
                "last_success_utc": "2026-12-21T04:30:00Z",
                "stale_since_utc": None,
                "consecutive_failures": 0,
                "recovered_from_outage": True,
                "window_start": "2026-11-04",
                "window_end": "2026-12-22",
                "fetched_rows": 20,
                "new_rows": 7,
                "total_rows": 4207,
            },
        },
        "consolidation": {
            "prev_unique_events": 25004,
            "new_unique_events": 25006,
            "net_new_events": 2,
            "prev_bridge_links": 54005,
            "new_bridge_links": 54012,
            "net_new_links": 7,
            "events_gained_agencies": 5,
            "events_upgraded_magnitude": 3,
            "per_agency_added_links": {"gfz": 7},
            "ran_at_utc": "2026-12-21T04:31:00Z",
        },
    }

    rec_path = tmp_path / "recovered_status.json"
    rec_summary = tmp_path / "recovered_summary.md"
    rec_path.write_text(json.dumps(recovered_status, indent=2), encoding="utf-8")

    env_rec = dict(os.environ)
    env_rec["GITHUB_STEP_SUMMARY"] = str(rec_summary)
    res_rec = subprocess.run(
        [sys.executable, str(REPO_ROOT / "pipelines" / "render_sync_summary.py"), "--status-file", str(rec_path)],
        capture_output=True,
        text=True,
        env=env_rec,
        check=False,
    )
    assert res_rec.returncode == 0
    assert "Sincronización sísmica: OK" in res_rec.stdout
    assert "✅ Sí" in res_rec.stdout
    assert "::notice " in res_rec.stdout
    assert "gfz" in res_rec.stdout
    assert "::warning " not in res_rec.stdout
    rec_md = rec_summary.read_text(encoding="utf-8")
    assert "`gfz`: +7" in rec_md


def test_7_workflow_yaml_and_resilience_contracts() -> None:
    """Valida sintaxis YAML y contratos de resiliencia en los 4 workflows de GitHub Actions."""
    workflows_dir = REPO_ROOT / ".github" / "workflows"
    expected_files = [
        "update-open-sources.yml",
        "deploy-pages.yml",
        "validate-odkn.yml",
        "update-sismos.yml",
    ]
    parsed: dict[str, Any] = {}
    for fname in expected_files:
        path = workflows_dir / fname
        assert path.is_file(), f"Falta workflow {path}"
        content = path.read_text(encoding="utf-8")
        assert "\r\n" not in content, f"CRLF detectado en {fname}"
        data = yaml.safe_load(content)
        assert isinstance(data, dict)
        assert "jobs" in data and data["jobs"]
        parsed[fname] = (content, data)

    # Verificar contrato de update-open-sources.yml
    uos_text, uos_yaml = parsed["update-open-sources.yml"]
    uos_steps = uos_yaml["jobs"]["sync-and-consolidate"]["steps"]
    step_runs = [s.get("run", "") for s in uos_steps]
    assert any("EXTRACT_RC=$?" in r and '"$EXTRACT_RC" -ne 2' in r for r in step_runs)
    assert any("git status --porcelain -- bundles/osc" in r for r in step_runs)
    assert any("pipelines/sync_status.json" in r and "git push origin main" in r for r in step_runs)

    # El último paso debe fallar (exit 1) DESPUÉS del commit/push cuando extract_rc == '2'
    last_step = uos_steps[-1]
    assert "steps.extract.outputs.extract_rc == '2'" in str(last_step.get("if", ""))
    assert "exit 1" in str(last_step.get("run", ""))

    # Verificar contrato de deploy-pages.yml
    _, dp_yaml = parsed["deploy-pages.yml"]
    on_block = dp_yaml.get("on", dp_yaml.get(True, {}))
    assert "workflow_run" in on_block
    assert "Sync Open Seismic Sources & Consolidate" in on_block["workflow_run"]["workflows"]
    assert "completed" in on_block["workflow_run"]["types"]
