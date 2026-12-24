---
type: Classification
title: "Departamentos de Bolivia (ISO 3166-2:BO)"
description: "Lista controlada de los nueve departamentos del Estado Plurinacional de Bolivia codificados conforme al estándar internacional ISO 3166-2:BO."
resource: "/classifications/departamentos_bolivia.csv"
tags:
  - clasificador
  - bolivia
  - geografia
  - iso-3166-2
  - "TLP:CLEAR"
sources:
  - id: dp-clasificaciones
    resource: "/classifications/datapackage.yaml"
    title: "Data Package de Clasificaciones de Referencia — Sismología de Bolivia"
  - id: iso-3166-bo
    resource: "https://www.iso.org/obp/ui/#iso:code:3166:BO"
    title: "ISO Online Browsing Platform: ISO 3166-2:BO"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
x-odkn:
  metadata:
    - path: /classifications/datapackage.yaml
      sha256: 447fe2203087c8c1d4d3bb7f0c333162c96d920b6fe1ef80e9dacd9253287a83
      standard: datapackage/2.0
  contracts:
    - path: /classifications/departamentos_bolivia.schema.json
      sha256: bec9e6a7e37ec9db1aa96633a05701020d9329721d2c20f93dac0cd221aa842b
      standard: tableschema/2.0
  distributions:
    - path: /classifications/departamentos_bolivia.csv
      sha256: c2b54e52236481a8d8e8aaa05c4765b59f0fcc2de5cd904881c899ac183a766e
      media_type: text/csv
      format: csv
      byte_size: 671
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
---

# Departamentos de Bolivia (ISO 3166-2:BO)

Catálogo controlado de los nueve departamentos de Bolivia identificados mediante sus códigos oficiales ISO 3166-2:BO (`BO-B` a `BO-T`).[^dp-clasificaciones][^iso-3166-bo]

## Contrato y Normalización

La nómina completa de códigos, nombres oficiales y notas vive exclusivamente en `departamentos_bolivia.csv` bajo el contrato [departamentos_bolivia.schema.json](departamentos_bolivia.schema.json), sin duplicación tabular en Markdown.[^dp-clasificaciones]

Esta clasificación sirve como vocabulario destino para estandarizar la variable textual [Región Base (`region_base`)](../variables/region_base.md). Antes de ejecutar cruces por departamento, los consumidores deben normalizar truncamientos históricos de acentos y variaciones del prefijo `Prov.` conforme a [Regímenes Históricos y Advertencias de Calidad del Catálogo OSC](../rules/regimenes_historicos_osc.md).

[^dp-clasificaciones]: Data Package (`/classifications/datapackage.yaml`) y Table Schema de `departamentos_bolivia.csv`.
[^iso-3166-bo]: International Organization for Standardization (ISO), códigos de subdivisión de Bolivia (`ISO 3166-2:BO`), https://www.iso.org/obp/ui/#iso:code:3166:BO.
