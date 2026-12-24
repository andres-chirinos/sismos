---
type: Dataset
title: "Sismología Cuadrante Bolivia — ISC Bulletin Relocalizado (Global)"
description: "Boletín sísmico global relocalizado del International Seismological Centre (ISC FDSNWS) integrando >130 agencias mundiales y regionales en [-75.0, -28.0, -52.0, -5.0] para M >= 3.5."
resource: "/data/fdsn_events.csv"
tags:
  - sismologia
  - bolivia
  - fdsnws
  - isc
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — ISC Bulletin Relocalizado (Global)"
  - id: fuente-oficial
    resource: "https://www.isc.ac.uk/iscbulletin/"
    title: "International Seismological Centre (ISC)"
  - id: regla-atribucion
    resource: "/rules/fuente_y_atribucion.md"
    title: "Fuente, Licencia y Reglas de Atribución"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:32:02Z"
x-odkn:
  labels:
    pref_label:
      es: "Sismología Cuadrante Bolivia — ISC Bulletin Relocalizado (Global)"
      en: "Bolivia Quadrant Seismology — ISC Relocated Bulletin (Global)"
  coverage:
    temporal:
      start: "2009-01-01T10:27:51Z"
      end: "2026-12-24T07:55:11Z"
      accrual_periodicity: "P7D"
    spatial_bbox: [-75.0, -28.0, -52.0, -5.0]
  contracts:
    - path: /data/fdsn_events.schema.json
      sha256: 2e5a9ffecc5dc16b882c84e50d02001d990e3fa1638e1602758ee755800afcad
      standard: tableschema/2.0
  distributions:
    - path: /data/fdsn_events.csv
      sha256: 3e84f56c17aaf214f95fd72c8d1ed42a75cf8aeaef4c152e2063af67e2c56abb
      media_type: text/csv
      format: csv
      byte_size: 6744976
    - path: /data/fdsn_events.parquet
      sha256: d07b01f1edc10d0a64569396cd940ba4de2bda1c00a7636315148351911df366
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 1062471
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://www.isc.ac.uk/fdsnws/event/1/query"
      engine: python
      job: pipelines/extract_open_sources.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /rules/fuente_y_atribucion.md
---

# Sismología Cuadrante Bolivia — ISC Bulletin Relocalizado (Global)

Catálogo sísmico abierto obtenido de **International Seismological Centre (ISC)** (`Global (Reino Unido; integra fases de CSN/GUC, IGP/LIM, INPRES/SJA, USP y OSC)`) dentro del cuadrante extendido de triangulación alrededor de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`).[^fuente-oficial][^contrato-dp] El snapshot actual contiene `19,120` eventos con cobertura UTC desde `2009-01-01T10:27:51Z` hasta `2026-12-24T07:55:11Z`.

## Contratos Físicos y Alcance

- Los tipos físicos, rangos y restricciones se definen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json) y [`datapackage.yaml`](../data/datapackage.yaml) (*Contract-First DRY*).[^contrato-dp]
- Umbral operativo `minmagnitude >= 3.5` para mantener el boletín relocalizado compacto y centrado en eventos triangulables.
- **Licencia y atribución:** `CC-BY-4.0` — International Seismological Centre (ISC) On-line Bulletin, https://doi.org/10.31905/D808B830. Consulte [Fuente, Licencia y Reglas de Atribución](../rules/fuente_y_atribucion.md).[^regla-atribucion]
- El ISC Bulletin revisado tiene un desfase científico habitual de ~24 meses; los meses recientes reflejan el boletín provisional ISC.

## Variables Clave

- [Fecha y Hora UTC (`fecha_hora_utc`)](../variables/fecha_hora_utc.md)
- [Magnitud (`magnitud`)](../variables/magnitud.md)
- [Profundidad Focal (`profundidad_km`)](../variables/profundidad_km.md)
- [Identificador de Evento de Agencia (`evento_id_agencia`)](../variables/evento_id_agencia.md)

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/fdsn_events.schema.json`.
[^fuente-oficial]: International Seismological Centre (ISC), https://www.isc.ac.uk/iscbulletin/.
[^regla-atribucion]: Regla de origen, licencia y atribución en `/rules/fuente_y_atribucion.md`.
