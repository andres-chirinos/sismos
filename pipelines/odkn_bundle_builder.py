#!/usr/bin/env python3
"""Generador reutilizable y determinístico de bundles ODKN v0.4 sobre OKF v0.3."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


GENERATED_BY = "antigravity/odkn-v0.4"
BBOX_CUADRANTE_BOLIVIA = [-75.0, -28.0, -52.0, -5.0]


def sha256_file(path: Path) -> tuple[str, int]:
    """Calcula SHA-256 hex (64 caracteres) y tamaño en bytes de un archivo."""
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest(), size


def write_lf(path: Path, text: str) -> None:
    """Escribe texto UTF-8 con finales de línea LF estrictos."""
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if not normalized.endswith("\n"):
        normalized += "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(normalized)


def write_json_lf(path: Path, obj: Any) -> None:
    """Escribe JSON indentado (2 espacios) UTF-8 con LF."""
    write_lf(path, json.dumps(obj, ensure_ascii=False, indent=2))


def fdsn_events_schema(*, include_gcmt_fields: bool = False) -> dict[str, Any]:
    """Retorna el Table Schema Frictionless v2 canónico para eventos sísmicos FDSN/abiertos.

    Mantiene exactamente UN campo `datetime` (`fecha_hora_utc`) para que `odkn profile`
    emita `observed_temporal` automáticamente sin ambigüedad.
    """
    fields: list[dict[str, Any]] = [
        {
            "name": "agencia_codigo",
            "type": "string",
            "description": "Código canónico de la agencia o catálogo fuente del registro sísmico.",
            "constraints": {"required": True},
        },
        {
            "name": "evento_id_agencia",
            "type": "string",
            "description": "Identificador único nativo del evento en la agencia fuente.",
            "constraints": {"required": True, "unique": True},
        },
        {
            "name": "fecha_hora_utc",
            "type": "datetime",
            "format": "%Y-%m-%d %H:%M:%S",
            "description": "Fecha y hora de origen en tiempo universal coordinado (UTC, YYYY-MM-DD HH:MM:SS).",
            "constraints": {"required": True},
        },
        {
            "name": "latitud",
            "type": "number",
            "description": "Latitud geográfica WGS84 del epicentro (grados decimales).",
            "constraints": {"required": True, "minimum": -90, "maximum": 90},
        },
        {
            "name": "longitud",
            "type": "number",
            "description": "Longitud geográfica WGS84 del epicentro (grados decimales).",
            "constraints": {"required": True, "minimum": -180, "maximum": 180},
        },
        {
            "name": "profundidad_km",
            "type": "number",
            "description": "Profundidad focal o hipocentral en kilómetros (positiva hacia abajo).",
            "constraints": {"required": False, "minimum": -10, "maximum": 800},
        },
        {
            "name": "magnitud",
            "type": "number",
            "description": "Magnitud sísmica preferida reportada por la agencia fuente.",
            "constraints": {"required": False, "minimum": -2, "maximum": 10},
        },
        {
            "name": "tipo_magnitud",
            "type": "string",
            "description": "Tipo o escala de magnitud reportada (Mw, mww, mb, ML, Me, md, etc.).",
            "constraints": {"required": False},
        },
        {
            "name": "autor_solucion",
            "type": "string",
            "description": "Autor o red que calculó la solución hipocentral preferida (p. ej. CSN, GUC, LIM, SJA, US, GFZ, USP).",
            "constraints": {"required": False},
        },
        {
            "name": "catalogo_origen",
            "type": "string",
            "description": "Subcatálogo o boletín de origen reportado por el servicio FDSN.",
            "constraints": {"required": False},
        },
        {
            "name": "contribuyente_original",
            "type": "string",
            "description": "Agencia contribuyente original reportada en la cabecera FDSN (clave para atribución regional).",
            "constraints": {"required": False},
        },
        {
            "name": "id_contribuyente",
            "type": "string",
            "description": "Identificador asignado por la agencia contribuyente original.",
            "constraints": {"required": False},
        },
        {
            "name": "region_texto",
            "type": "string",
            "description": "Denominación geográfica o región Flinn-Engdahl reportada por la agencia.",
            "constraints": {"required": False},
        },
        {
            "name": "tipo_evento",
            "type": "string",
            "description": "Tipo de evento sísmico reportado (earthquake, quarry blast, etc.).",
            "constraints": {"required": False},
        },
        {
            "name": "url_evento",
            "type": "string",
            "format": "uri",
            "description": "URL oficial de consulta o ficha del evento en la agencia fuente.",
            "constraints": {"required": True},
        },
        {
            "name": "licencia_origen",
            "type": "string",
            "description": "Identificador SPDX o referencia oficial de licencia/términos de la fuente.",
            "constraints": {"required": True},
        },
        {
            "name": "atribucion_texto",
            "type": "string",
            "description": "Texto canónico de atribución institucional para este registro.",
            "constraints": {"required": True},
        },
        {
            "name": "capturado_en",
            "type": "string",
            "description": "Marca temporal UTC de extracción/normalización (ISO-8601, almacenada como string).",
            "constraints": {"required": True},
        },
    ]

    if include_gcmt_fields:
        fields.extend(
            [
                {
                    "name": "momento_escalar_dyn_cm",
                    "type": "number",
                    "description": "Momento sísmico escalar M0 en dinas-centímetro (Global CMT).",
                    "constraints": {"required": False, "minimum": 0},
                },
                {
                    "name": "strike_1",
                    "type": "integer",
                    "description": "Rumbo (strike) del primer plano nodal del tensor de momento (0–360 grados).",
                    "constraints": {"required": False, "minimum": 0, "maximum": 360},
                },
                {
                    "name": "dip_1",
                    "type": "integer",
                    "description": "Buzamiento (dip) del primer plano nodal (0–90 grados).",
                    "constraints": {"required": False, "minimum": 0, "maximum": 90},
                },
                {
                    "name": "rake_1",
                    "type": "integer",
                    "description": "Ángulo de deslizamiento (rake/slip) del primer plano nodal (-180 a 180 grados).",
                    "constraints": {"required": False, "minimum": -180, "maximum": 180},
                },
                {
                    "name": "strike_2",
                    "type": "integer",
                    "description": "Rumbo (strike) del segundo plano nodal del tensor de momento (0–360 grados).",
                    "constraints": {"required": False, "minimum": 0, "maximum": 360},
                },
                {
                    "name": "dip_2",
                    "type": "integer",
                    "description": "Buzamiento (dip) del segundo plano nodal (0–90 grados).",
                    "constraints": {"required": False, "minimum": 0, "maximum": 90},
                },
                {
                    "name": "rake_2",
                    "type": "integer",
                    "description": "Ángulo de deslizamiento (rake/slip) del segundo plano nodal (-180 a 180 grados).",
                    "constraints": {"required": False, "minimum": -180, "maximum": 180},
                },
            ]
        )

    return {
        "$schema": "https://specs.frictionlessdata.io/schemas/table-schema.json",
        "fields": fields,
        "primaryKey": ["evento_id_agencia"],
        "missingValues": [""],
    }


@dataclass(frozen=True)
class SourceBundleSpec:
    slug: str
    title: str
    title_en: str
    description: str
    agency_name: str
    agency_url: str
    api_endpoint: str
    license_spdx: str
    license_url: str
    attribution_text: str
    region_scope: str
    accrual_periodicity: str | None
    resource_name: str = "fdsn_events"
    dataset_slug: str = "eventos_sismicos"
    include_gcmt_fields: bool = False
    min_magnitude_note: str = "Sin filtro mínimo de magnitud adicional al umbral operativo de la agencia."
    extra_notes: list[str] = field(default_factory=list)


def _yaml_str(val: str) -> str:
    return json.dumps(val, ensure_ascii=False)


def write_source_bundle(
    bundle_dir: Path,
    spec: SourceBundleSpec,
    *,
    row_count: int,
    temporal_start: str,
    temporal_end: str,
    generated_at: str,
    log_date: str,
) -> None:
    """Genera/actualiza un bundle ODKN v0.4 completo y estrictamente conforme para una fuente abierta."""
    data_dir = bundle_dir / "data"
    csv_path = data_dir / f"{spec.resource_name}.csv"
    parquet_path = data_dir / f"{spec.resource_name}.parquet"
    schema_path = data_dir / f"{spec.resource_name}.schema.json"
    dp_path = data_dir / "datapackage.yaml"

    if not csv_path.is_file() or not parquet_path.is_file():
        raise FileNotFoundError(f"Faltan distribuciones CSV/Parquet en {data_dir}")

    # 1. .gitattributes
    write_lf(bundle_dir / ".gitattributes", "* text=auto eol=lf")

    # 2. Table Schema & datapackage.yaml
    schema_obj = fdsn_events_schema(include_gcmt_fields=spec.include_gcmt_fields)
    write_json_lf(schema_path, schema_obj)

    dp_yaml = "\n".join(
        [
            f"name: sismos-{spec.slug}",
            f"title: {_yaml_str(spec.title)}",
            f"description: {_yaml_str(spec.description)}",
            "licenses:",
            f"  - name: {spec.license_spdx}",
            f"    path: {_yaml_str(spec.license_url)}",
            "sources:",
            f"  - title: {_yaml_str(spec.agency_name)}",
            f"    path: {_yaml_str(spec.agency_url)}",
            "resources:",
            f"  - name: {spec.resource_name}",
            f"    path: {spec.resource_name}.csv",
            "    format: csv",
            "    mediatype: text/csv",
            "    encoding: utf-8",
            f"    schema: {spec.resource_name}.schema.json",
            f"  - name: {spec.resource_name}_parquet",
            f"    path: {spec.resource_name}.parquet",
            "    format: parquet",
            "    mediatype: application/vnd.apache.parquet",
            f"    schema: {spec.resource_name}.schema.json",
        ]
    )
    write_lf(dp_path, dp_yaml)

    # 3. Hashes exactos
    csv_sha, csv_size = sha256_file(csv_path)
    pq_sha, pq_size = sha256_file(parquet_path)
    schema_sha, _ = sha256_file(schema_path)

    # 4. Root index.md
    base_uri = f"https://github.com/andres-chirinos/sismos/bundles/{spec.slug}/"
    index_md = "\n".join(
        [
            "---",
            'okf_version: "0.3"',
            f"title: {_yaml_str(spec.title)}",
            f"description: {_yaml_str(spec.description)}",
            f"license: {_yaml_str(spec.license_spdx)}",
            "x-odkn:",
            f"  base_uri: {base_uri}",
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
            f"# {spec.title}",
            "",
            f"Bundle ODKN v0.4 autónomo de eventos sísmicos extraídos de **{spec.agency_name}** dentro del cuadrante extendido de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`), listo para federación y triangulación multiagencia.",
            "",
            "## Datasets",
            "",
            f"* [{spec.title}](datasets/{spec.dataset_slug}.md) - Catálogo normalizado FDSN (`{row_count:,}` eventos, `{temporal_start[:10]}` a `{temporal_end[:10]}`) en CSV y Parquet.",
            "",
            "## Variables",
            "",
            "* [Índice de Variables y Schema Index](variables/index.md) - Definiciones semánticas Contract-First DRY enlazadas al contrato físico.",
            "",
            "## Reglas",
            "",
            "* [Fuente, Licencia y Reglas de Atribución](rules/fuente_y_atribucion.md) - Licenciamiento abierto, cobertura espacial, umbrales y atribución institucional obligatoria.",
            "",
            "## Registro de Curación",
            "",
            "* [Registro de Curación](log.md) - Bitácora cronológica del bundle.",
        ]
    )
    write_lf(bundle_dir / "index.md", index_md)

    # 5. log.md (sin frontmatter)
    log_md = "\n".join(
        [
            "# Registro de Curación",
            "",
            f"## {log_date}",
            "",
            f"- **Extracción y empaquetado ODKN v0.4 (`{GENERATED_BY}`):** Generado bundle independiente `bundles/{spec.slug}` a partir de `{spec.api_endpoint}` (`{row_count:,}` eventos en el cuadrante `[-75.0, -28.0, -52.0, -5.0]`, cobertura UTC `{temporal_start}` a `{temporal_end}`).",
            f"- **Atribución y licencia:** `{spec.license_spdx}` — {spec.attribution_text}.",
        ]
    )
    write_lf(bundle_dir / "log.md", log_md)

    # 6. datasets/index.md (sin frontmatter) & datasets/<dataset_slug>.md
    write_lf(
        bundle_dir / "datasets" / "index.md",
        "\n".join(
            [
                "# Datasets",
                "",
                f"* [{spec.title}]({spec.dataset_slug}.md) - Catálogo sísmico normalizado (`{row_count:,}` filas, CSV y Parquet).",
            ]
        ),
    )

    accrual_line = (
        f'      accrual_periodicity: "{spec.accrual_periodicity}"'
        if spec.accrual_periodicity
        else "      accrual_periodicity: null"
    )
    extra_bullets = "".join(f"- {note}\n" for note in spec.extra_notes)
    dataset_md = "\n".join(
        [
            "---",
            "type: Dataset",
            f"title: {_yaml_str(spec.title)}",
            f"description: {_yaml_str(spec.description)}",
            f"resource: {_yaml_str(f'/data/{spec.resource_name}.csv')}",
            "tags:",
            "  - sismologia",
            "  - bolivia",
            "  - fdsnws",
            f"  - {spec.slug}",
            '  - "TLP:CLEAR"',
            "sources:",
            "  - id: contrato-dp",
            '    resource: "/data/datapackage.yaml"',
            f"    title: {_yaml_str(f'Data Package de {spec.title}')}",
            "  - id: fuente-oficial",
            f"    resource: {_yaml_str(spec.agency_url)}",
            f"    title: {_yaml_str(spec.agency_name)}",
            "  - id: regla-atribucion",
            '    resource: "/rules/fuente_y_atribucion.md"',
            '    title: "Fuente, Licencia y Reglas de Atribución"',
            "generated:",
            f"  by: {_yaml_str(GENERATED_BY)}",
            f"  at: {_yaml_str(generated_at)}",
            "x-odkn:",
            "  labels:",
            "    pref_label:",
            f"      es: {_yaml_str(spec.title)}",
            f"      en: {_yaml_str(spec.title_en)}",
            "  coverage:",
            "    temporal:",
            f"      start: {_yaml_str(temporal_start)}",
            f"      end: {_yaml_str(temporal_end)}",
            accrual_line,
            f"    spatial_bbox: {json.dumps(BBOX_CUADRANTE_BOLIVIA)}",
            "  contracts:",
            f"    - path: /data/{spec.resource_name}.schema.json",
            f"      sha256: {schema_sha}",
            "      standard: tableschema/2.0",
            "  distributions:",
            f"    - path: /data/{spec.resource_name}.csv",
            f"      sha256: {csv_sha}",
            "      media_type: text/csv",
            "      format: csv",
            f"      byte_size: {csv_size}",
            f"    - path: /data/{spec.resource_name}.parquet",
            f"      sha256: {pq_sha}",
            "      media_type: application/vnd.apache.parquet",
            "      format: parquet",
            f"      byte_size: {pq_size}",
            "  lineage:",
            "    - relation: prov:wasDerivedFrom",
            f"      ref: {_yaml_str(spec.api_endpoint)}",
            "      engine: python",
            "      job: pipelines/extract_open_sources.py",
            '      repository: "https://github.com/andres-chirinos/sismos"',
            "  relations:",
            "    - predicate: dct:spatial",
            "      ref: wikidata:Q750",
            "    - predicate: skos:related",
            "      path: /rules/fuente_y_atribucion.md",
            "---",
            "",
            f"# {spec.title}",
            "",
            f"Catálogo sísmico abierto obtenido de **{spec.agency_name}** (`{spec.region_scope}`) dentro del cuadrante extendido de triangulación alrededor de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`).[^fuente-oficial][^contrato-dp] El snapshot actual contiene `{row_count:,}` eventos con cobertura UTC desde `{temporal_start}` hasta `{temporal_end}`.",
            "",
            "## Contratos Físicos y Alcance",
            "",
            f"- Los tipos físicos, rangos y restricciones se definen exclusivamente en [`{spec.resource_name}.schema.json`](../data/{spec.resource_name}.schema.json) y [`datapackage.yaml`](../data/datapackage.yaml) (*Contract-First DRY*).[^contrato-dp]",
            f"- {spec.min_magnitude_note}",
            f"- **Licencia y atribución:** `{spec.license_spdx}` — {spec.attribution_text}. Consulte [Fuente, Licencia y Reglas de Atribución](../rules/fuente_y_atribucion.md).[^regla-atribucion]",
            extra_bullets.rstrip(),
            "",
            "## Variables Clave",
            "",
            "- [Fecha y Hora UTC (`fecha_hora_utc`)](../variables/fecha_hora_utc.md)",
            "- [Magnitud (`magnitud`)](../variables/magnitud.md)",
            "- [Profundidad Focal (`profundidad_km`)](../variables/profundidad_km.md)",
            "- [Identificador de Evento de Agencia (`evento_id_agencia`)](../variables/evento_id_agencia.md)",
            "",
            f"[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/{spec.resource_name}.schema.json`.",
            f"[^fuente-oficial]: {spec.agency_name}, {spec.agency_url}.",
            "[^regla-atribucion]: Regla de origen, licencia y atribución en `/rules/fuente_y_atribucion.md`.",
        ]
    )
    write_lf(bundle_dir / "datasets" / f"{spec.dataset_slug}.md", dataset_md)

    # 7. variables/ (Contract-First DRY)
    vars_info = [
        (
            "evento_id_agencia",
            "Identificador de Evento de Agencia (`evento_id_agencia`)",
            f"Clave primaria opaca asignada por {spec.agency_name} para trazar y atribuir cada evento en cruces multiagencia.",
            "Identifica de forma única e inmutable cada solución sísmica dentro de este catálogo fuente, preservando la trazabilidad directa hacia el servicio oficial en `url_evento`.",
        ),
        (
            "fecha_hora_utc",
            "Fecha y Hora de Origen UTC (`fecha_hora_utc`)",
            f"Marca temporal de origen en UTC (YYYY-MM-DD HH:MM:SS) utilizada como eje de sincronización y triangulación multiagencia en {spec.agency_name}.",
            "Constituye la columna temporal canónica única del esquema tabular para compatibilidad con `odkn profile` y sirve como eje principal de emparejamiento espacio-temporal con los demás bundles del catálogo.",
        ),
        (
            "magnitud",
            "Magnitud Sísmica (`magnitud`)",
            f"Magnitud sísmica preferida reportada por {spec.agency_name}, acompañada por su escala explícita en `tipo_magnitud`.",
            "Debe interpretarse siempre junto con `tipo_magnitud` (`Mw`, `mb`, `ML`, `Me`), dado que existen diferencias sistemáticas entre escalas locales y magnitud de momento.",
        ),
        (
            "profundidad_km",
            "Profundidad Focal (`profundidad_km`)",
            f"Profundidad hipocentral en kilómetros reportada por {spec.agency_name} (positiva hacia abajo).",
            "Valores fijos frecuentes como `10.0 km` o `33.0 km` suelen indicar profundidades restringidas por defecto cuando la geometría de estaciones cercanas es insuficiente; en la consolidación multiagencia se comparan contra soluciones regionales y relocalizadas.",
        ),
    ]
    var_index_lines = ["# Variables", ""]
    for col, vtitle, vdesc, vbody in vars_info:
        var_index_lines.append(f"* [{vtitle}]({col}.md) - {vdesc}")
        vmd = "\n".join(
            [
                "---",
                "type: Variable",
                f"title: {_yaml_str(vtitle)}",
                f"description: {_yaml_str(vdesc)}",
                f"resource: {_yaml_str(f'/data/datapackage.yaml#{spec.resource_name}/{col}')}",
                "tags:",
                "  - variable",
                f"  - {spec.slug}",
                '  - "TLP:CLEAR"',
                "sources:",
                "  - id: contrato-dp",
                '    resource: "/data/datapackage.yaml"',
                f"    title: {_yaml_str(f'Data Package de {spec.title}')}",
                "  - id: fuente-oficial",
                f"    resource: {_yaml_str(spec.agency_url)}",
                f"    title: {_yaml_str(spec.agency_name)}",
                "generated:",
                f"  by: {_yaml_str(GENERATED_BY)}",
                f"  at: {_yaml_str(generated_at)}",
                "x-odkn:",
                "  relations:",
                "    - predicate: skos:related",
                f"      path: /datasets/{spec.dataset_slug}.md",
                "---",
                "",
                f"# {vtitle}",
                "",
                f"{vbody}[^fuente-oficial]",
                "",
                f"El tipo físico, formato y restricciones residen exclusivamente en [`{spec.resource_name}.schema.json`](../data/{spec.resource_name}.schema.json).[^contrato-dp]",
                "",
                "[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.",
                f"[^fuente-oficial]: {spec.agency_name}, {spec.agency_url}.",
            ]
        )
        write_lf(bundle_dir / "variables" / f"{col}.md", vmd)
    write_lf(bundle_dir / "variables" / "index.md", "\n".join(var_index_lines))

    # 8. rules/
    write_lf(
        bundle_dir / "rules" / "index.md",
        "\n".join(
            [
                "# Reglas de Fuente y Atribución",
                "",
                "* [Fuente, Licencia y Reglas de Atribución](fuente_y_atribucion.md) - Política de acceso abierto, alcance espacial y atribución obligatoria.",
            ]
        ),
    )
    rule_md = "\n".join(
        [
            "---",
            "type: Rule",
            'title: "Fuente, Licencia y Reglas de Atribución"',
            f"description: {_yaml_str(f'Regla de procedencia, licencia ({spec.license_spdx}) y atribución obligatoria para los datos sísmicos de {spec.agency_name}.')}",
            "tags:",
            "  - rule",
            "  - atribucion",
            "  - licencia",
            f"  - {spec.slug}",
            '  - "TLP:CLEAR"',
            "sources:",
            "  - id: fuente-oficial",
            f"    resource: {_yaml_str(spec.agency_url)}",
            f"    title: {_yaml_str(spec.agency_name)}",
            "  - id: licencia-oficial",
            f"    resource: {_yaml_str(spec.license_url)}",
            f"    title: {_yaml_str(f'Licencia / Términos ({spec.license_spdx})')}",
            "generated:",
            f"  by: {_yaml_str(GENERATED_BY)}",
            f"  at: {_yaml_str(generated_at)}",
            "x-odkn:",
            "  relations:",
            "    - predicate: skos:related",
            f"      path: /datasets/{spec.dataset_slug}.md",
            "---",
            "",
            "# Fuente, Licencia y Reglas de Atribución",
            "",
            f"Este bundle se construye exclusivamente mediante consultas abiertas al servicio oficial de **{spec.agency_name}** (`{spec.api_endpoint}`).[^fuente-oficial]",
            "",
            "## Condiciones de Uso y Atribución",
            "",
            f"- **Licencia declarada:** `{spec.license_spdx}`.[^licencia-oficial]",
            f"- **Atribución obligatoria por evento:** `{spec.attribution_text}` (preservada en la columna `atribucion_texto` y propagada automáticamente al catálogo maestro `bundles/consolidado`).",
            f"- **Cuadrante geográfico:** `[-75.0, -28.0, -52.0, -5.0]` (cuadrante extendido de ~500 km alrededor de Bolivia).",
            f"- **Filtro de magnitud:** {spec.min_magnitude_note}",
            "",
            f"[^fuente-oficial]: {spec.agency_name}, {spec.agency_url}.",
            f"[^licencia-oficial]: Referencia de licencia y términos de uso ({spec.license_spdx}), {spec.license_url}.",
        ]
    )
    write_lf(bundle_dir / "rules" / "fuente_y_atribucion.md", rule_md)

    # 9. Layer 2 (.odkn/access) & Layer 3 (.odkn/policy)
    max_csv_hint = max(10_485_760, csv_size * 2)
    max_pq_hint = max(5_242_880, pq_size * 2)
    access_obj = {
        "schema_version": "0.4",
        "concept_id": f"datasets/{spec.dataset_slug}",
        "resources": [
            {
                "id": f"{spec.slug}-parquet-l0",
                "access_kind": "tabular-descriptor",
                "distribution_ref": f"data/{spec.resource_name}.parquet",
                "contract_ref": f"data/{spec.resource_name}.schema.json",
                "connector_id": "duckdb-tabular",
                "capabilities": ["sql-filter", "column-projection", "aggregation"],
                "max_bytes_hint": max_pq_hint,
            },
            {
                "id": f"{spec.slug}-csv-l0",
                "access_kind": "tabular-descriptor",
                "distribution_ref": f"data/{spec.resource_name}.csv",
                "contract_ref": f"data/{spec.resource_name}.schema.json",
                "connector_id": "duckdb-tabular",
                "capabilities": ["sql-filter", "streaming-csv"],
                "max_bytes_hint": max_csv_hint,
            },
        ],
    }
    write_json_lf(bundle_dir / ".odkn" / "access" / "datasets" / f"{spec.dataset_slug}.access.json", access_obj)

    policy_obj = {
        "schema_version": "0.3",
        "concept_id": f"datasets/{spec.dataset_slug}",
        "authoritative": False,
        "access_tier_hint": "L0",
        "client_guardrails": {
            "allow_external_llm_context": True,
            "has_personal_data": False,
        },
    }
    write_json_lf(bundle_dir / ".odkn" / "policy" / "datasets" / f"{spec.dataset_slug}.policy.json", policy_obj)
