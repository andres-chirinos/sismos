---
type: Variable
title: "Fecha y Hora de Origen UTC (`fecha_hora_utc`)"
description: "Marca temporal de origen en UTC (YYYY-MM-DD HH:MM:SS) utilizada como eje de sincronización y triangulación multiagencia en Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory."
resource: "/data/datapackage.yaml#gcmt_moment_tensors/fecha_hora_utc"
tags:
  - variable
  - gcmt
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Tensores de Momento Cuadrante Bolivia — Global CMT (EE.UU.)"
  - id: fuente-oficial
    resource: "https://www.globalcmt.org/CMTfiles.html"
    title: "Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-25T21:28:05Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/tensores_momento_gcmt.md
---

# Fecha y Hora de Origen UTC (`fecha_hora_utc`)

Constituye la columna temporal canónica única del esquema tabular para compatibilidad con `odkn profile` y sirve como eje principal de emparejamiento espacio-temporal con los demás bundles del catálogo.[^fuente-oficial]

El tipo físico, formato y restricciones residen exclusivamente en [`gcmt_moment_tensors.schema.json`](../data/gcmt_moment_tensors.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.
[^fuente-oficial]: Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory, https://www.globalcmt.org/CMTfiles.html.
