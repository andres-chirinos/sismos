---
type: Dataset
title: "Catálogo Sísmico Consolidado Multiagencia — Cuadrante de Bolivia"
description: "Tabla maestra deduplicada (1 fila por evento físico) obtenida mediante triangulación espacio-temporal de 8 bundles ODKN sísmicos (OSC, USGS, EMSC, GFZ, USP-BR, ISC, Global CMT y CSN Chile) con consenso, dispersión y atribución institucional."
resource: "/data/sismos_consolidado.csv"
tags:
  - sismologia
  - bolivia
  - consolidado
  - triangulacion
  - multiagencia
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package del Catálogo Sísmico Consolidado"
  - id: regla-consolidacion
    resource: "/rules/metodologia_consolidacion_y_atribucion.md"
    title: "Metodología de Consolidación, Deduplicación y Atribución Multiagencia"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-31T12:39:19Z"
x-odkn:
  labels:
    pref_label:
      es: "Catálogo Sísmico Consolidado Multiagencia — Cuadrante de Bolivia"
      en: "Consolidated Multi-Agency Seismic Catalog — Bolivia Quadrant"
  coverage:
    temporal:
      start: "2009-01-01T10:27:51Z"
      end: "2026-12-31T09:51:47Z"
      accrual_periodicity: "PT12H"
    spatial_bbox: [-75.0, -28.0, -52.0, -5.0]
  contracts:
    - path: /data/sismos_consolidado.schema.json
      sha256: 878b1db8f02bdde8964c4b099c86934314c04c43b8c230fc20ab66668018cbc0
      standard: tableschema/2.0
  distributions:
    - path: /data/sismos_consolidado.csv
      sha256: c5ee7b5e69cea9430abeb0228369878812e2d95731c350410bfb7c0cf71f5d23
      media_type: text/csv
      format: csv
      byte_size: 16966118
    - path: /data/sismos_consolidado.parquet
      sha256: e3acbb0bc5b3061222da80c268e41ee956369ec1ddbdea1c6c469f69647581e9
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 5665290
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://github.com/andres-chirinos/sismos/blob/main/bundles.yaml"
      engine: python
      job: pipelines/consolidate.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /datasets/sismos_fuentes_enlace.md
    - predicate: skos:related
      path: /rules/metodologia_consolidacion_y_atribucion.md
---

# Catálogo Sísmico Consolidado Multiagencia — Cuadrante de Bolivia

Tabla maestra deduplicada con **`56,880` eventos sísmicos físicos únicos** en el cuadrante `[-75.0, -28.0, -52.0, -5.0]` (`2009-01-01T10:27:51Z` a `2026-12-31T09:51:47Z`), generada por `pipelines/consolidate.py` a partir de `8` bundles fuente independientes (`osc=4,805`, `usgs=11,217`, `emsc=41,320`, `gfz=5,790`, `usp_br=6,807`, `isc=19,134`, `gcmt=996`, `csn_cl=22,211`).[^contrato-dp][^regla-consolidacion]

- **Eventos triangulados por `>= 2` agencias:** `27,785` (`48.8%`).
- **Eventos dentro del bounding box de Bolivia (`[-69.64, -22.90, -57.45, -9.67]`):** `25,190`.
- **Eventos con tensor de momento `Mw` y planos nodales (`Global CMT`):** `996`.
- **Atribución íntegra:** cada fila incluye `fuentes_lista`, `subagencias_contribuyentes`, `licencias_involucradas` y `atribucion_fuentes`, complementados por la trazabilidad 1:N en [Tabla Puente de Enlace y Atribución por Fuente](sismos_fuentes_enlace.md).

Los nombres de columnas, tipos y restricciones residen exclusivamente en [`sismos_consolidado.schema.json`](../data/sismos_consolidado.schema.json).[^contrato-dp]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema `/data/sismos_consolidado.schema.json`.
[^regla-consolidacion]: Metodología normativa de clustering, jerarquía preferida y atribución en `/rules/metodologia_consolidacion_y_atribucion.md`.
