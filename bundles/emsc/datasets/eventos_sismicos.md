---
type: Dataset
title: "Sismología Cuadrante Bolivia — EMSC / CSEM SeismicPortal (Europa)"
description: "Catálogo sísmico abierto del European-Mediterranean Seismological Centre (EMSC/CSEM FDSNWS, CC-BY-4.0) en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0] para M >= 3.0."
resource: "/data/fdsn_events.csv"
tags:
  - sismologia
  - bolivia
  - fdsnws
  - emsc
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — EMSC / CSEM SeismicPortal (Europa)"
  - id: fuente-oficial
    resource: "https://www.seismicportal.eu/fdsn-wsevent.html"
    title: "European-Mediterranean Seismological Centre (EMSC / CSEM)"
  - id: regla-atribucion
    resource: "/rules/fuente_y_atribucion.md"
    title: "Fuente, Licencia y Reglas de Atribución"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-26T20:16:23Z"
x-odkn:
  labels:
    pref_label:
      es: "Sismología Cuadrante Bolivia — EMSC / CSEM SeismicPortal (Europa)"
      en: "Bolivia Quadrant Seismology — EMSC / CSEM SeismicPortal (Europe)"
  coverage:
    temporal:
      start: "2009-01-01T23:10:00Z"
      end: "2026-12-26T19:17:24Z"
      accrual_periodicity: "PT12H"
    spatial_bbox: [-75.0, -28.0, -52.0, -5.0]
  contracts:
    - path: /data/fdsn_events.schema.json
      sha256: 2e5a9ffecc5dc16b882c84e50d02001d990e3fa1638e1602758ee755800afcad
      standard: tableschema/2.0
  distributions:
    - path: /data/fdsn_events.csv
      sha256: 2f750392ce78b232912755fa49e741b88b44a662aac9b2dbc6c15d3b88a17645
      media_type: text/csv
      format: csv
      byte_size: 12764534
    - path: /data/fdsn_events.parquet
      sha256: 778428718e04c1e0a394ade11099d9b3c643b00433745adac4365672b38a42ea
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 1795280
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://www.seismicportal.eu/fdsnws/event/1/query"
      engine: python
      job: pipelines/extract_open_sources.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /rules/fuente_y_atribucion.md
---

# Sismología Cuadrante Bolivia — EMSC / CSEM SeismicPortal (Europa)

Catálogo sísmico abierto obtenido de **European-Mediterranean Seismological Centre (EMSC / CSEM)** (`Europa / Global (integra contribuciones regionales CSN, IGP, INPRES)`) dentro del cuadrante extendido de triangulación alrededor de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`).[^fuente-oficial][^contrato-dp] El snapshot actual contiene `41,243` eventos con cobertura UTC desde `2009-01-01T23:10:00Z` hasta `2026-12-26T19:17:24Z`.

## Contratos Físicos y Alcance

- Los tipos físicos, rangos y restricciones se definen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json) y [`datapackage.yaml`](../data/datapackage.yaml) (*Contract-First DRY*).[^contrato-dp]
- Umbral operativo `minmag >= 3.0` para capturar sismicidad regional relevante manteniendo el paquete compacto (< 50 MiB).
- **Licencia y atribución:** `CC-BY-4.0` — EMSC / CSEM SeismicPortal FDSN Event Web Service (CC BY 4.0). Consulte [Fuente, Licencia y Reglas de Atribución](../rules/fuente_y_atribucion.md).[^regla-atribucion]
- Incluye soluciones contribuyentes en tiempo real de agencias sudamericanas (p. ej. `CSN` Chile, `IGP` Perú, `INPRES` Argentina) preservadas en `autor_solucion` y `contribuyente_original`.

## Variables Clave

- [Fecha y Hora UTC (`fecha_hora_utc`)](../variables/fecha_hora_utc.md)
- [Magnitud (`magnitud`)](../variables/magnitud.md)
- [Profundidad Focal (`profundidad_km`)](../variables/profundidad_km.md)
- [Identificador de Evento de Agencia (`evento_id_agencia`)](../variables/evento_id_agencia.md)

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/fdsn_events.schema.json`.
[^fuente-oficial]: European-Mediterranean Seismological Centre (EMSC / CSEM), https://www.seismicportal.eu/fdsn-wsevent.html.
[^regla-atribucion]: Regla de origen, licencia y atribución en `/rules/fuente_y_atribucion.md`.
