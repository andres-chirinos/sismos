---
type: Dataset
title: "Tensores de Momento Cuadrante Bolivia — Global CMT (EE.UU.)"
description: "Catálogo de tensores de momento centroide (Mw y planos nodales strike/dip/rake) del Global CMT Project (Lamont-Doherty / Harvard) en [-75.0, -28.0, -52.0, -5.0] desde 2009."
resource: "/data/gcmt_moment_tensors.csv"
tags:
  - sismologia
  - bolivia
  - fdsnws
  - gcmt
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Tensores de Momento Cuadrante Bolivia — Global CMT (EE.UU.)"
  - id: fuente-oficial
    resource: "https://www.globalcmt.org/CMTfiles.html"
    title: "Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory"
  - id: regla-atribucion
    resource: "/rules/fuente_y_atribucion.md"
    title: "Fuente, Licencia y Reglas de Atribución"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:32:02Z"
x-odkn:
  labels:
    pref_label:
      es: "Tensores de Momento Cuadrante Bolivia — Global CMT (EE.UU.)"
      en: "Bolivia Quadrant Moment Tensors — Global CMT Project (USA)"
  coverage:
    temporal:
      start: "2009-01-24T19:30:18Z"
      end: "2026-08-20T18:00:18Z"
      accrual_periodicity: "P7D"
    spatial_bbox: [-75.0, -28.0, -52.0, -5.0]
  contracts:
    - path: /data/gcmt_moment_tensors.schema.json
      sha256: 533910a1f769dd6418527048a9365232d90a9cdac0b1f037ba92a440a5d8437d
      standard: tableschema/2.0
  distributions:
    - path: /data/gcmt_moment_tensors.csv
      sha256: 8876b6fd99308b70a93bed55c953675ecf587c007038e104a270cfc90f8d8cc5
      media_type: text/csv
      format: csv
      byte_size: 329160
    - path: /data/gcmt_moment_tensors.parquet
      sha256: 3419bc5c471af3d8705c24445fd2208350a354b1bc699658234ed446a54b0441
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 80563
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://www.ldeo.columbia.edu/~gcmt/projects/CMT/catalog/jan76_dec25.ndk.gz"
      engine: python
      job: pipelines/extract_open_sources.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /rules/fuente_y_atribucion.md
---

# Tensores de Momento Cuadrante Bolivia — Global CMT (EE.UU.)

Catálogo sísmico abierto obtenido de **Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory** (`EE.UU. / Global (mecanismos focales Mw >= ~4.7)`) dentro del cuadrante extendido de triangulación alrededor de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`).[^fuente-oficial][^contrato-dp] El snapshot actual contiene `995` eventos con cobertura UTC desde `2009-01-24T19:30:18Z` hasta `2026-08-20T18:00:18Z`.

## Contratos Físicos y Alcance

- Los tipos físicos, rangos y restricciones se definen exclusivamente en [`gcmt_moment_tensors.schema.json`](../data/gcmt_moment_tensors.schema.json) y [`datapackage.yaml`](../data/datapackage.yaml) (*Contract-First DRY*).[^contrato-dp]
- Incluye todas las soluciones de tensor de momento centroide publicadas por Global CMT (`jan76_dec25.ndk.gz` + `qcmt.ndk`) en el cuadrante desde 2009.
- **Licencia y atribución:** `CC-BY-4.0` — Global CMT Project (Dziewonski et al., 1981; Ekström et al., 2012), https://www.globalcmt.org/. Consulte [Fuente, Licencia y Reglas de Atribución](../rules/fuente_y_atribucion.md).[^regla-atribucion]


## Variables Clave

- [Fecha y Hora UTC (`fecha_hora_utc`)](../variables/fecha_hora_utc.md)
- [Magnitud (`magnitud`)](../variables/magnitud.md)
- [Profundidad Focal (`profundidad_km`)](../variables/profundidad_km.md)
- [Identificador de Evento de Agencia (`evento_id_agencia`)](../variables/evento_id_agencia.md)

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/gcmt_moment_tensors.schema.json`.
[^fuente-oficial]: Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory, https://www.globalcmt.org/CMTfiles.html.
[^regla-atribucion]: Regla de origen, licencia y atribución en `/rules/fuente_y_atribucion.md`.
