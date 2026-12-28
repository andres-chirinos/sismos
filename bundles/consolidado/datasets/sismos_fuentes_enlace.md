---
type: Dataset
title: "Tabla Puente de Enlace y Atribución por Fuente (`sismos_fuentes_enlace`)"
description: "Tabla relacional 1:N que vincula cada evento físico consolidado con todos sus registros fuente originales, distancias al consenso, URLs oficiales, licencias y textos de atribución institucional."
resource: "/data/sismos_fuentes_enlace.csv"
tags:
  - sismologia
  - atribucion
  - linaje
  - triangulacion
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
  at: "2026-12-28T13:36:10Z"
x-odkn:
  labels:
    pref_label:
      es: "Tabla Puente de Enlace y Atribución por Fuente"
      en: "Multi-Agency Seismic Attribution and Source Bridge Table"
  coverage:
    temporal:
      start: "2009-01-01T10:27:51Z"
      end: "2026-12-28T13:19:42Z"
      accrual_periodicity: "PT12H"
    spatial_bbox: [-75.0, -28.0, -52.0, -5.0]
  contracts:
    - path: /data/sismos_fuentes_enlace.schema.json
      sha256: 20c52476818945e5ac96d878a1c148174c3fc3e8205c7d2f4cd8346d5c94ad1c
      standard: tableschema/2.0
  distributions:
    - path: /data/sismos_fuentes_enlace.csv
      sha256: 199320686614e0f8cacd8763b4e295fee5f80a97b91b9a9f4d9f9be1af3c48ba
      media_type: text/csv
      format: csv
      byte_size: 15709736
    - path: /data/sismos_fuentes_enlace.parquet
      sha256: f7c6e19c31e041ddc12644cc6e5e00578fe3f34409853e770b239f41ebf7660b
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 4840618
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
      path: /datasets/sismos_consolidado.md
    - predicate: skos:related
      path: /classifications/agencias_atribucion.md
    - predicate: skos:related
      path: /rules/metodologia_consolidacion_y_atribucion.md
---

# Tabla Puente de Enlace y Atribución por Fuente (`sismos_fuentes_enlace`)

Contiene los **`112,218` registros fuente originales** provenientes de los `8` bundles del repositorio enlazados mediante `evento_consolidado_id` hacia [Catálogo Sísmico Consolidado Multiagencia](sismos_consolidado.md) y mediante `agencia_codigo` hacia [Agencias Sísmicas y Atribución Institucional](../classifications/agencias_atribucion.md).[^contrato-dp][^regla-consolidacion]

Permite auditar exactamente qué agencia aportó el hipocentro preferido (`es_hipocentro_preferido`), cuál aportó la magnitud preferida (`es_magnitud_preferida`), cuál fue la discrepancia espacial (`distancia_consenso_km`) y temporal (`delta_segundos_consenso`) de cada solución, y conservar intacta la licencia (`licencia_origen`) y la atribución institucional completa en 3FN (`agencia_codigo`, `evento_id_agencia`, `contribuyente_original`).

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema `/data/sismos_fuentes_enlace.schema.json`.
[^regla-consolidacion]: Metodología de consolidación y atribución en `/rules/metodologia_consolidacion_y_atribucion.md`.
