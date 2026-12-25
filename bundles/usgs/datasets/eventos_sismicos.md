---
type: Dataset
title: "Sismología Cuadrante Bolivia — USGS ComCat (EE.UU.)"
description: "Catálogo sísmico abierto del U.S. Geological Survey (USGS ComCat FDSNWS) en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0] desde 2009."
resource: "/data/fdsn_events.csv"
tags:
  - sismologia
  - bolivia
  - fdsnws
  - usgs
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — USGS ComCat (EE.UU.)"
  - id: fuente-oficial
    resource: "https://earthquake.usgs.gov/fdsnws/event/1/"
    title: "U.S. Geological Survey (USGS) — Earthquake Hazards Program"
  - id: regla-atribucion
    resource: "/rules/fuente_y_atribucion.md"
    title: "Fuente, Licencia y Reglas de Atribución"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:46:12Z"
x-odkn:
  labels:
    pref_label:
      es: "Sismología Cuadrante Bolivia — USGS ComCat (EE.UU.)"
      en: "Bolivia Quadrant Seismology — USGS ComCat (USA)"
  coverage:
    temporal:
      start: "2009-01-01T23:09:59Z"
      end: "2026-12-24T07:55:11Z"
      accrual_periodicity: "PT12H"
    spatial_bbox: [-75.0, -28.0, -52.0, -5.0]
  contracts:
    - path: /data/fdsn_events.schema.json
      sha256: 2e5a9ffecc5dc16b882c84e50d02001d990e3fa1638e1602758ee755800afcad
      standard: tableschema/2.0
  distributions:
    - path: /data/fdsn_events.csv
      sha256: 45b5491ff50e239937f5ac1d07fb45c6a322f096068f4f0504165288dedd5535
      media_type: text/csv
      format: csv
      byte_size: 3519209
    - path: /data/fdsn_events.parquet
      sha256: 2ce8d29fdbc5b6d80d00111cf1c86b36bf09ca792532833df4b6b2caf10146bd
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 723450
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://earthquake.usgs.gov/fdsnws/event/1/query"
      engine: python
      job: pipelines/extract_open_sources.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /rules/fuente_y_atribucion.md
---

# Sismología Cuadrante Bolivia — USGS ComCat (EE.UU.)

Catálogo sísmico abierto obtenido de **U.S. Geological Survey (USGS) — Earthquake Hazards Program** (`EE.UU. / Global`) dentro del cuadrante extendido de triangulación alrededor de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`).[^fuente-oficial][^contrato-dp] El snapshot actual contiene `11,203` eventos con cobertura UTC desde `2009-01-01T23:09:59Z` hasta `2026-12-24T07:55:11Z`.

## Contratos Físicos y Alcance

- Los tipos físicos, rangos y restricciones se definen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json) y [`datapackage.yaml`](../data/datapackage.yaml) (*Contract-First DRY*).[^contrato-dp]
- Sin filtro mínimo adicional (todos los eventos USGS ComCat en el cuadrante desde 2009).
- **Licencia y atribución:** `CC0-1.0` — U.S. Geological Survey (USGS) Earthquake Hazards Program — ComCat Catalog (Public Domain). Consulte [Fuente, Licencia y Reglas de Atribución](../rules/fuente_y_atribucion.md).[^regla-atribucion]


## Variables Clave

- [Fecha y Hora UTC (`fecha_hora_utc`)](../variables/fecha_hora_utc.md)
- [Magnitud (`magnitud`)](../variables/magnitud.md)
- [Profundidad Focal (`profundidad_km`)](../variables/profundidad_km.md)
- [Identificador de Evento de Agencia (`evento_id_agencia`)](../variables/evento_id_agencia.md)

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/fdsn_events.schema.json`.
[^fuente-oficial]: U.S. Geological Survey (USGS) — Earthquake Hazards Program, https://earthquake.usgs.gov/fdsnws/event/1/.
[^regla-atribucion]: Regla de origen, licencia y atribución en `/rules/fuente_y_atribucion.md`.
