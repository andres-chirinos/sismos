---
type: Dataset
title: "Sismología Cuadrante Bolivia — Centro de Sismologia da USP / RSBR (Brasil)"
description: "Catálogo sísmico regional abierto del Centro de Sismologia da Universidade de São Paulo (IAG-USP / RSBR FDSNWS) en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0]."
resource: "/data/fdsn_events.csv"
tags:
  - sismologia
  - bolivia
  - fdsnws
  - usp_br
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — Centro de Sismologia da USP / RSBR (Brasil)"
  - id: fuente-oficial
    resource: "https://moho.iag.usp.br/rq/event"
    title: "Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR"
  - id: regla-atribucion
    resource: "/rules/fuente_y_atribucion.md"
    title: "Fuente, Licencia y Reglas de Atribución"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:32:02Z"
x-odkn:
  labels:
    pref_label:
      es: "Sismología Cuadrante Bolivia — Centro de Sismologia da USP / RSBR (Brasil)"
      en: "Bolivia Quadrant Seismology — USP Seismological Center / RSBR (Brazil)"
  coverage:
    temporal:
      start: "2009-06-15T22:15:45Z"
      end: "2026-12-18T14:24:19Z"
      accrual_periodicity: "P1D"
    spatial_bbox: [-75.0, -28.0, -52.0, -5.0]
  contracts:
    - path: /data/fdsn_events.schema.json
      sha256: 2e5a9ffecc5dc16b882c84e50d02001d990e3fa1638e1602758ee755800afcad
      standard: tableschema/2.0
  distributions:
    - path: /data/fdsn_events.csv
      sha256: 7e511fe1dec045c7d08750c7eca0edfa7f4098930f387a0cedc3322560be9e9c
      media_type: text/csv
      format: csv
      byte_size: 2063534
    - path: /data/fdsn_events.parquet
      sha256: 72a5e5ee4afad71884eb2935b7538b25b88bb2d5f6bdb4acbb2fc618cf02dc3d
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 434601
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://moho.iag.usp.br/fdsnws/event/1/query"
      engine: python
      job: pipelines/extract_open_sources.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /rules/fuente_y_atribucion.md
---

# Sismología Cuadrante Bolivia — Centro de Sismologia da USP / RSBR (Brasil)

Catálogo sísmico abierto obtenido de **Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR** (`Brasil / Sudamérica (flanco oriental, Pantanal y Chaco)`) dentro del cuadrante extendido de triangulación alrededor de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`).[^fuente-oficial][^contrato-dp] El snapshot actual contiene `6,807` eventos con cobertura UTC desde `2009-06-15T22:15:45Z` hasta `2026-12-18T14:24:19Z`.

## Contratos Físicos y Alcance

- Los tipos físicos, rangos y restricciones se definen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json) y [`datapackage.yaml`](../data/datapackage.yaml) (*Contract-First DRY*).[^contrato-dp]
- Sin filtro mínimo adicional (todos los eventos USP/RSBR en el cuadrante desde 2009).
- **Licencia y atribución:** `CC-BY-4.0` — Centro de Sismologia da USP / Rede Sismográfica Brasileira (RSBR) — FDSN Event Web Service. Consulte [Fuente, Licencia y Reglas de Atribución](../rules/fuente_y_atribucion.md).[^regla-atribucion]


## Variables Clave

- [Fecha y Hora UTC (`fecha_hora_utc`)](../variables/fecha_hora_utc.md)
- [Magnitud (`magnitud`)](../variables/magnitud.md)
- [Profundidad Focal (`profundidad_km`)](../variables/profundidad_km.md)
- [Identificador de Evento de Agencia (`evento_id_agencia`)](../variables/evento_id_agencia.md)

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/fdsn_events.schema.json`.
[^fuente-oficial]: Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR, https://moho.iag.usp.br/rq/event.
[^regla-atribucion]: Regla de origen, licencia y atribución en `/rules/fuente_y_atribucion.md`.
