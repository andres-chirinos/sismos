---
type: Dataset
title: "Glosario Sísmico Institucional del OSC"
description: "Tabla estructurada de los 72 términos sísmicos publicados en las 17 pestañas alfabéticas de /cultura/ del Observatorio San Calixto, materializados además como conceptos individuales en concepts/."
resource: "/data/glosario_sismico.csv"
status: draft
tags:
  - sismologia
  - bolivia
  - glosario
  - vocabulario
  - observatorio-san-calixto
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: osc-cultura
    resource: "https://osc.org.bo/cultura/"
    title: "Observatorio San Calixto — Cultura Sísmica y Glosario A–Z"
  - id: conceptos-idx
    resource: "/concepts/index.md"
    title: "Índice de Conceptos del Dominio Sísmico"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Glosario Sísmico Institucional del OSC"
      en: "OSC Institutional Seismic Glossary"
    alt_label:
      es:
        - "Glosario A–Z de cultura sísmica OSC"
      en:
        - "OSC A–Z Seismology Terms"
  contracts:
    - path: /data/glosario_sismico.schema.json
      sha256: c52b4c174bc3cc62656c0d74097be7b5f069d8aa450f6c215dbc434f9174ddd1
      standard: tableschema/2.0
  distributions:
    - path: /data/glosario_sismico.csv
      sha256: 12c23bb1ca3009e73ecf9a6cad15bfdefb6e6e4748b3708cc3c5591ae010b712
      media_type: text/csv
      format: csv
      byte_size: 19606
    - path: /data/glosario_sismico.parquet
      sha256: 4da80b03fa432e5677d00a4aac8cad351c8e36dae80b141d46e2f5f1ec4647f0
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 14336
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://osc.org.bo/cultura/"
      engine: python
      job: obs_san_calixto_extract.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: skos:related
      path: /concepts/index.md
    - predicate: skos:related
      path: /concepts/sismo.md
    - predicate: skos:related
      path: /concepts/profundidad_focal.md
    - predicate: skos:related
      path: /concepts/amenaza_sismica.md
---

# Glosario Sísmico Institucional del OSC

Representación tabular completa de los `72` términos sísmicos publicados por el Observatorio San Calixto (OSC) en `17` pestañas alfabéticas (`A:6, B:1, C:5, D:2, E:7, F:6, G:3, H:2, I:3, L:3, M:9, O:5, P:7, R:3, S:5, T:2, Z:3`) dentro de `https://osc.org.bo/cultura/`.[^osc-cultura][^contrato-dp] Nótese que la pestaña `D` contiene dos entradas: `distancia_epicentral` y `distribucion_de_poisson`.

Este conjunto alimenta directamente el vocabulario controlado del paquete en [Conceptos del Dominio Sísmico](../concepts/index.md), donde cada uno de los `72` términos dispone de su propio archivo `.md` (`profundidad_focal` y `amenaza_sismica` se fusionan con los conceptos nucleares homónimos).[^conceptos-idx] **La actualización automatizada queda suspendida desde el `2026-12-24`** por los Términos de Uso del OSC (`2026-12-21`, `§3`/`§5`), habilitable solo manualmente con autorización escrita (`osc@osc.org.bo`).

## Contratos Físicos y Distribuciones

Los tipos y restricciones residen en [glosario_sismico.schema.json](../data/glosario_sismico.schema.json) y [datapackage.yaml](../data/datapackage.yaml).[^contrato-dp]

- `data/glosario_sismico.csv`: distribución tabular UTF-8 sin BOM (LF).
- `data/glosario_sismico.parquet`: espejo columnar tipado para DuckDB y Arrow.

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/glosario_sismico.schema.json`.
[^osc-cultura]: Observatorio San Calixto (OSC), glosario sísmico institucional en `/cultura/`, https://osc.org.bo/cultura/.
[^conceptos-idx]: Índice de conceptos SKOS en `/concepts/index.md`.
