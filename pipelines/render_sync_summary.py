#!/usr/bin/env python3
"""Renderiza un resumen Markdown en español y anotaciones de GitHub Actions
a partir de `pipelines/sync_status.json`.

Escribe el reporte en `$GITHUB_STEP_SUMMARY` (si está definido o se indica con
`--summary-file`) e imprime tanto el reporte como las líneas `::warning::` y
`::notice::` a stdout.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STATUS_FILE = REPO_ROOT / "pipelines" / "sync_status.json"

AGENCY_LABELS: dict[str, str] = {
    "usgs": "USGS",
    "emsc": "EMSC",
    "gfz": "GFZ",
    "usp_br": "USP-BR",
    "isc": "ISC",
    "gcmt": "GCMT",
    "osc": "OSC",
    "csn_cl": "CSN-CL",
}

BANNER_BY_STATUS: dict[str, str] = {
    "ok": "## ✅ Sincronización sísmica: OK",
    "partial_failure": "## ⚠️ Sincronización sísmica: Parcial — con fuentes caídas",
    "total_failure": "## ❌ Sincronización sísmica: Fallo total",
}


def _escape_md(value: Any) -> str:
    text = str(value).replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
    text = " ".join(text.split())
    return text.replace("|", "\\|")


def _escape_gha_message(value: Any) -> str:
    text = str(value)
    return (
        text.replace("%", "%25")
        .replace("\r", "%0D")
        .replace("\n", "%0A")
    )


def _escape_gha_property(value: Any) -> str:
    return (
        _escape_gha_message(value)
        .replace(":", "%3A")
        .replace(",", "%2C")
    )


def _truncate(text: str, max_len: int = 120) -> str:
    cleaned = " ".join(text.replace("\r\n", " ").replace("\n", " ").split())
    if len(cleaned) <= max_len:
        return cleaned
    return cleaned[: max(1, max_len - 1)].rstrip() + "…"


def _fmt_utc(ts: Any) -> str:
    if not ts:
        return "—"
    raw = str(ts).strip()
    if not raw:
        return "—"
    if len(raw) >= 16 and "T" in raw:
        date_part, time_part = raw.split("T", 1)
        return f"{date_part} {time_part[:5]} UTC"
    return _escape_md(raw)


def _fmt_window(start: Any, end: Any) -> str:
    if not start and not end:
        return "—"
    s = str(start)[:10] if start else "?"
    e = str(end)[:10] if end else "?"
    return f"{_escape_md(s)} → {_escape_md(e)}"


def _fmt_rows(new_rows: Any, total_rows: Any) -> str:
    has_new = isinstance(new_rows, int) and not isinstance(new_rows, bool)
    has_total = isinstance(total_rows, int) and not isinstance(total_rows, bool)
    if has_new and has_total:
        return f"+{new_rows:,} / {total_rows:,}"
    if has_total:
        return f"— / {total_rows:,}"
    if has_new:
        return f"+{new_rows:,} / —"
    return "—"


def _fmt_outage(stale_since: Any, consecutive_failures: Any) -> str:
    fails = consecutive_failures if isinstance(consecutive_failures, int) and not isinstance(consecutive_failures, bool) else 0
    if stale_since and fails > 0:
        return f"{_fmt_utc(stale_since)} ({fails})"
    if stale_since:
        return _fmt_utc(stale_since)
    if fails > 0:
        return f"{fails} fallo(s)"
    return "—"


def _fmt_signed(value: Any) -> str:
    if isinstance(value, int) and not isinstance(value, bool):
        return f"+{value:,}" if value > 0 else f"{value:,}"
    return "—"


def _ordered_slugs(status: dict[str, Any]) -> list[str]:
    sources = status.get("sources") if isinstance(status.get("sources"), dict) else {}
    requested = status.get("sources_requested") if isinstance(status.get("sources_requested"), list) else []
    ordered: list[str] = []
    seen: set[str] = set()
    for slug in requested:
        if isinstance(slug, str) and slug not in seen:
            ordered.append(slug)
            seen.add(slug)
    for slug in sorted(sources.keys()):
        if isinstance(slug, str) and slug not in seen:
            ordered.append(slug)
            seen.add(slug)
    return ordered


def render_markdown(status: dict[str, Any]) -> str:
    """Construye el reporte completo en Markdown (español) a partir del JSON de estado."""
    overall = str(status.get("overall_status") or "desconocido")
    banner = BANNER_BY_STATUS.get(overall, f"## ℹ️ Sincronización sísmica: {_escape_md(overall)}")

    updated_at = _fmt_utc(status.get("updated_at_utc"))
    mode = status.get("mode")
    requested = status.get("sources_requested") if isinstance(status.get("sources_requested"), list) else []
    succeeded = status.get("sources_succeeded") if isinstance(status.get("sources_succeeded"), list) else []
    failed = status.get("sources_failed") if isinstance(status.get("sources_failed"), list) else []

    meta_parts = [f"**Actualizado:** {updated_at}"]
    if mode:
        meta_parts.append(f"**Modo:** `{_escape_md(mode)}`")
    if requested:
        meta_parts.append(f"**Fuentes exitosas:** {len(succeeded)}/{len(requested)}")
    if failed:
        failed_fmt = ", ".join(f"`{_escape_md(s)}`" for s in failed)
        meta_parts.append(f"**Fuentes caídas:** {failed_fmt}")

    lines: list[str] = [
        banner,
        "",
        " · ".join(meta_parts),
        "",
        "### Estado por agencia",
        "",
        "| Agencia | Estado | Último éxito | Caída desde / Fallos consecutivos | Ventana consultada | Filas nuevas / Total | Recuperada | Error |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]

    sources = status.get("sources") if isinstance(status.get("sources"), dict) else {}
    slugs = _ordered_slugs(status)

    if not slugs:
        lines.append("| — | Sin fuentes registradas | — | — | — | — | — | — |")
    else:
        for slug in slugs:
            info = sources.get(slug) if isinstance(sources.get(slug), dict) else {}
            label = AGENCY_LABELS.get(slug, slug.upper())
            agencia_cell = f"**{_escape_md(label)}** (`{_escape_md(slug)}`)"

            src_status = info.get("status")
            if src_status == "ok":
                estado_cell = "✅ OK"
            elif src_status == "failed":
                estado_cell = "❌ Fallo"
            else:
                estado_cell = _escape_md(src_status or "—")

            ultimo_exito_cell = _fmt_utc(info.get("last_success_utc"))
            caida_cell = _fmt_outage(info.get("stale_since_utc"), info.get("consecutive_failures"))
            ventana_cell = _fmt_window(info.get("window_start"), info.get("window_end"))
            filas_cell = _fmt_rows(info.get("new_rows"), info.get("total_rows"))
            recuperada_cell = "✅ Sí" if info.get("recovered_from_outage") is True else "—"

            err_cat = info.get("error_category")
            err_msg = info.get("error_message")
            if src_status == "failed" or err_cat or err_msg:
                cat_txt = f"`{_escape_md(err_cat)}`" if err_cat else "`error`"
                msg_txt = _escape_md(_truncate(str(err_msg), 120)) if err_msg else ""
                error_cell = f"{cat_txt}: {msg_txt}" if msg_txt else cat_txt
            else:
                error_cell = "—"

            lines.append(
                f"| {agencia_cell} | {estado_cell} | {ultimo_exito_cell} | {caida_cell} | "
                f"{ventana_cell} | {filas_cell} | {recuperada_cell} | {error_cell} |"
            )

    lines.extend(["", "### Consolidación y re-triangulación", ""])

    consolidation = status.get("consolidation")
    if isinstance(consolidation, dict) and consolidation:
        net_events = _fmt_signed(consolidation.get("net_new_events"))
        prev_ev = consolidation.get("prev_unique_events")
        new_ev = consolidation.get("new_unique_events")
        if isinstance(prev_ev, int) and isinstance(new_ev, int):
            net_events = f"{net_events} ({prev_ev:,} → {new_ev:,})"

        net_links = _fmt_signed(consolidation.get("net_new_links"))
        prev_lk = consolidation.get("prev_bridge_links")
        new_lk = consolidation.get("new_bridge_links")
        if isinstance(prev_lk, int) and isinstance(new_lk, int):
            net_links = f"{net_links} ({prev_lk:,} → {new_lk:,})"

        gained = consolidation.get("events_gained_agencies")
        gained_str = f"{gained:,}" if isinstance(gained, int) and not isinstance(gained, bool) else "—"

        upgraded = consolidation.get("events_upgraded_magnitude")
        upgraded_str = f"{upgraded:,}" if isinstance(upgraded, int) and not isinstance(upgraded, bool) else "—"

        per_agency = consolidation.get("per_agency_added_links")
        if isinstance(per_agency, dict) and per_agency:
            parts = [
                f"`{_escape_md(k)}`: +{v:,}" if isinstance(v, int) else f"`{_escape_md(k)}`: {_escape_md(v)}"
                for k, v in sorted(per_agency.items())
            ]
            per_agency_str = ", ".join(parts)
        else:
            per_agency_str = "Sin enlaces nuevos"

        lines.extend([
            "| Métrica | Valor |",
            "| --- | --- |",
            f"| Eventos consolidados netos nuevos (`net_new_events`) | {net_events} |",
            f"| Enlaces agencia–evento netos nuevos (`net_new_links`) | {net_links} |",
            f"| Eventos que ganaron agencias (`events_gained_agencies`) | {gained_str} |",
            f"| Eventos con magnitud preferida actualizada (`events_upgraded_magnitude`) | {upgraded_str} |",
            f"| Enlaces agregados por agencia (`per_agency_added_links`) | {per_agency_str} |",
        ])
        if consolidation.get("ran_at_utc"):
            lines.append(f"| Ejecución de consolidación | {_fmt_utc(consolidation.get('ran_at_utc'))} |")
    else:
        lines.append("_Consolidación no ejecutada en esta corrida._")

    return "\n".join(lines) + "\n"


def collect_annotations(status: dict[str, Any]) -> list[str]:
    """Genera comandos de anotación de GitHub Actions (`::warning::` y `::notice::`)."""
    annotations: list[str] = []
    sources = status.get("sources") if isinstance(status.get("sources"), dict) else {}

    # Fuentes caídas: respetar sources_failed y cubrir cualquier entrada con status=="failed".
    failed_slugs: list[str] = []
    seen_failed: set[str] = set()
    for slug in (status.get("sources_failed") or []):
        if isinstance(slug, str) and slug not in seen_failed:
            failed_slugs.append(slug)
            seen_failed.add(slug)
    for slug in _ordered_slugs(status):
        info = sources.get(slug) if isinstance(sources.get(slug), dict) else {}
        if info.get("status") == "failed" and slug not in seen_failed:
            failed_slugs.append(slug)
            seen_failed.add(slug)

    for slug in failed_slugs:
        info = sources.get(slug) if isinstance(sources.get(slug), dict) else {}
        label = AGENCY_LABELS.get(slug, slug.upper())
        cat = info.get("error_category") or "unknown_error"
        msg = _truncate(str(info.get("error_message") or "sin detalle de error"), 200)
        fails = info.get("consecutive_failures")
        fails_val = fails if isinstance(fails, int) and not isinstance(fails, bool) else 1
        stale = info.get("stale_since_utc") or "desconocida"
        title = _escape_gha_property(f"Fuente sísmica caída ({label})")
        body = _escape_gha_message(
            f"La fuente {slug} falló ({cat}, fallos consecutivos: {fails_val}, caída desde: {stale}): {msg}"
        )
        annotations.append(f"::warning title={title}::{body}")

    # Fuentes recuperadas tras una caída previa.
    for slug in _ordered_slugs(status):
        info = sources.get(slug) if isinstance(sources.get(slug), dict) else {}
        if info.get("recovered_from_outage") is True:
            label = AGENCY_LABELS.get(slug, slug.upper())
            new_rows = info.get("new_rows")
            total_rows = info.get("total_rows")
            new_txt = f"{new_rows:,}" if isinstance(new_rows, int) and not isinstance(new_rows, bool) else "0"
            total_txt = f"{total_rows:,}" if isinstance(total_rows, int) and not isinstance(total_rows, bool) else "0"
            title = _escape_gha_property(f"Fuente sísmica recuperada ({label})")
            body = _escape_gha_message(
                f"La fuente {slug} se recuperó de una caída previa (filas nuevas: {new_txt}, total: {total_txt})."
            )
            annotations.append(f"::notice title={title}::{body}")

    return annotations


def render_summary(
    status_file: Path = DEFAULT_STATUS_FILE,
    summary_file: Path | None = None,
) -> tuple[str, list[str]]:
    """Lee `status_file`, genera el Markdown y anotaciones, y escribe en `summary_file` si se indica."""
    data = json.loads(status_file.read_text(encoding="utf-8"))
    markdown = render_markdown(data)
    annotations = collect_annotations(data)

    if summary_file is not None:
        summary_file.parent.mkdir(parents=True, exist_ok=True)
        with summary_file.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(markdown)
            if not markdown.endswith("\n"):
                fh.write("\n")

    return markdown, annotations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Renderiza el resumen Markdown y anotaciones de sincronización desde sync_status.json."
    )
    parser.add_argument(
        "status_path",
        nargs="?",
        default=None,
        help="Ruta posicional opcional a sync_status.json.",
    )
    parser.add_argument(
        "--status-file",
        dest="status_file",
        default=None,
        help=f"Ruta al archivo sync_status.json (por defecto: {DEFAULT_STATUS_FILE}).",
    )
    parser.add_argument(
        "--summary-file",
        dest="summary_file",
        default=None,
        help="Archivo donde anexar el resumen Markdown (por defecto: $GITHUB_STEP_SUMMARY si está definido).",
    )
    args = parser.parse_args(argv)

    raw_status = args.status_file or args.status_path
    status_file = Path(raw_status) if raw_status else DEFAULT_STATUS_FILE

    raw_summary = args.summary_file or os.environ.get("GITHUB_STEP_SUMMARY")
    summary_file = Path(raw_summary) if raw_summary else None

    if not status_file.exists():
        fallback = (
            "## ❌ Sincronización sísmica: Fallo total\n\n"
            f"No se encontró el archivo de estado `{_escape_md(status_file)}`.\n"
        )
        if summary_file is not None:
            summary_file.parent.mkdir(parents=True, exist_ok=True)
            with summary_file.open("a", encoding="utf-8", newline="\n") as fh:
                fh.write(fallback)
        sys.stdout.write(fallback)
        sys.stdout.write(
            f"::warning title=Estado de sincronización ausente::No se encontró {_escape_gha_message(status_file)}.\n"
        )
        return 1

    markdown, annotations = render_summary(status_file=status_file, summary_file=summary_file)
    sys.stdout.write(markdown)
    for line in annotations:
        sys.stdout.write(line + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
