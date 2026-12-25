---
type: Dataset
title: "Sismología Cuadrante Bolivia — CSN Chile Relocalizado 2009–2020 (Zenodo)"
description: "Subconjunto en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0] (2009–2020, M >= 3.0) del Catálogo Sísmico Chileno Relocalizado del CSN / Universidad de Chile publicado en Zenodo bajo CC-BY-4.0."
resource: "/data/fdsn_events.csv"
tags:
  - sismologia
  - bolivia
  - fdsnws
  - csn_cl
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — CSN Chile Relocalizado 2009–2020 (Zenodo)"
  - id: fuente-oficial
    resource: "https://zenodo.org/records/13146436"
    title: "Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436)"
  - id: regla-atribucion
    resource: "/rules/fuente_y_atribucion.md"
    title: "Fuente, Licencia y Reglas de Atribución"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:32:02Z"
x-odkn:
  labels:
    pref_label:
      es: "Sismología Cuadrante Bolivia — CSN Chile Relocalizado 2009–2020 (Zenodo)"
      en: "Bolivia Quadrant Seismology — CSN Chile Relocated 2009–2020 (Zenodo)"
  coverage:
    temporal:
      start: "2009-01-02T16:35:49Z"
      end: "2020-07-15T22:47:20Z"
      accrual_periodicity: null
    spatial_bbox: [-75.0, -28.0, -52.0, -5.0]
  contracts:
    - path: /data/fdsn_events.schema.json
      sha256: 2e5a9ffecc5dc16b882c84e50d02001d990e3fa1638e1602758ee755800afcad
      standard: tableschema/2.0
  distributions:
    - path: /data/fdsn_events.csv
      sha256: 6d6d1d418cf390820dfc08c036a264d4f9290423a97ba17a965977a8678fb4a3
      media_type: text/csv
      format: csv
      byte_size: 9167766
    - path: /data/fdsn_events.parquet
      sha256: b35f2e1f7607b2e01189500b6c25a126f38882d5b81fc297c238a5f5afdb01f2
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 1132328
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://zenodo.org/api/records/13146436"
      engine: python
      job: pipelines/extract_open_sources.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /rules/fuente_y_atribucion.md
---

# Sismología Cuadrante Bolivia — CSN Chile Relocalizado 2009–2020 (Zenodo)

Catálogo sísmico abierto obtenido de **Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436)** (`Chile (Arica, Tarapacá, Antofagasta — frontera occidental con Potosí y Oruro)`) dentro del cuadrante extendido de triangulación alrededor de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`).[^fuente-oficial][^contrato-dp] El snapshot actual contiene `22,211` eventos con cobertura UTC desde `2009-01-02T16:35:49Z` hasta `2020-07-15T22:47:20Z`.

## Contratos Físicos y Alcance

- Los tipos físicos, rangos y restricciones se definen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json) y [`datapackage.yaml`](../data/datapackage.yaml) (*Contract-First DRY*).[^contrato-dp]
- Archivo histórico relocalizado cerrado (`2009–2020`, `M >= 3.0`) en `[-75.0, -28.0, -52.0, -5.0]`; para 2021–presente las soluciones CSN llegan vía `bundles/emsc` y `bundles/isc`.
- **Licencia y atribución:** `CC-BY-4.0` — Centro Sismológico Nacional (CSN, Universidad de Chile) — Chilean Seismic Catalogue 1982–mid-2020, Potin & Ruiz, Zenodo DOI 10.5281/zenodo.13146436 (CC BY 4.0). Consulte [Fuente, Licencia y Reglas de Atribución](../rules/fuente_y_atribucion.md).[^regla-atribucion]


## Variables Clave

- [Fecha y Hora UTC (`fecha_hora_utc`)](../variables/fecha_hora_utc.md)
- [Magnitud (`magnitud`)](../variables/magnitud.md)
- [Profundidad Focal (`profundidad_km`)](../variables/profundidad_km.md)
- [Identificador de Evento de Agencia (`evento_id_agencia`)](../variables/evento_id_agencia.md)

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/fdsn_events.schema.json`.
[^fuente-oficial]: Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436), https://zenodo.org/records/13146436.
[^regla-atribucion]: Regla de origen, licencia y atribución en `/rules/fuente_y_atribucion.md`.
