---
type: Dataset
title: "Sismología Cuadrante Bolivia — GFZ GEOFON + Red IPOC (Europa)"
description: "Catálogo sísmico abierto del GFZ German Research Centre for Geosciences (GEOFON FDSNWS, CC-BY-4.0) con cobertura andina reforzada por la red IPOC (CX) en [-75.0, -28.0, -52.0, -5.0]."
resource: "/data/fdsn_events.csv"
tags:
  - sismologia
  - bolivia
  - fdsnws
  - gfz
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — GFZ GEOFON + Red IPOC (Europa)"
  - id: fuente-oficial
    resource: "https://geofon.gfz.de/fdsnws/event/1/"
    title: "GFZ German Research Centre for Geosciences — GEOFON Program"
  - id: regla-atribucion
    resource: "/rules/fuente_y_atribucion.md"
    title: "Fuente, Licencia y Reglas de Atribución"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-26T20:16:23Z"
x-odkn:
  labels:
    pref_label:
      es: "Sismología Cuadrante Bolivia — GFZ GEOFON + Red IPOC (Europa)"
      en: "Bolivia Quadrant Seismology — GFZ GEOFON + IPOC Network (Europe)"
  coverage:
    temporal:
      start: "2009-01-01T23:10:00Z"
      end: "2026-12-26T14:57:33Z"
      accrual_periodicity: "PT12H"
    spatial_bbox: [-75.0, -28.0, -52.0, -5.0]
  contracts:
    - path: /data/fdsn_events.schema.json
      sha256: 2e5a9ffecc5dc16b882c84e50d02001d990e3fa1638e1602758ee755800afcad
      standard: tableschema/2.0
  distributions:
    - path: /data/fdsn_events.csv
      sha256: 2541c6086c5ac750513b99fefdea5e7c1cc4acb495151a75daeca5113823d4a5
      media_type: text/csv
      format: csv
      byte_size: 1648242
    - path: /data/fdsn_events.parquet
      sha256: 7949fabda9aaad282b38392ae8e00a652a3d8d72597f7e838ac60beb54e8afb0
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 311037
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://geofon.gfz.de/fdsnws/event/1/query"
      engine: python
      job: pipelines/extract_open_sources.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /rules/fuente_y_atribucion.md
---

# Sismología Cuadrante Bolivia — GFZ GEOFON + Red IPOC (Europa)

Catálogo sísmico abierto obtenido de **GFZ German Research Centre for Geosciences — GEOFON Program** (`Europa (Alemania) / Andes Centrales (Red IPOC CX)`) dentro del cuadrante extendido de triangulación alrededor de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`).[^fuente-oficial][^contrato-dp] El snapshot actual contiene `5,785` eventos con cobertura UTC desde `2009-01-01T23:10:00Z` hasta `2026-12-26T14:57:33Z`.

## Contratos Físicos y Alcance

- Los tipos físicos, rangos y restricciones se definen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json) y [`datapackage.yaml`](../data/datapackage.yaml) (*Contract-First DRY*).[^contrato-dp]
- Sin filtro mínimo adicional (todos los eventos GFZ GEOFON en el cuadrante desde 2009).
- **Licencia y atribución:** `CC-BY-4.0` — GFZ German Research Centre for Geosciences — GEOFON Seismic Catalog (CC BY 4.0). Consulte [Fuente, Licencia y Reglas de Atribución](../rules/fuente_y_atribucion.md).[^regla-atribucion]


## Variables Clave

- [Fecha y Hora UTC (`fecha_hora_utc`)](../variables/fecha_hora_utc.md)
- [Magnitud (`magnitud`)](../variables/magnitud.md)
- [Profundidad Focal (`profundidad_km`)](../variables/profundidad_km.md)
- [Identificador de Evento de Agencia (`evento_id_agencia`)](../variables/evento_id_agencia.md)

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/fdsn_events.schema.json`.
[^fuente-oficial]: GFZ German Research Centre for Geosciences — GEOFON Program, https://geofon.gfz.de/fdsnws/event/1/.
[^regla-atribucion]: Regla de origen, licencia y atribución en `/rules/fuente_y_atribucion.md`.
