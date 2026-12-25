---
type: Variable
title: "Profundidad Focal (`profundidad_km`)"
description: "Profundidad hipocentral en kilómetros reportada por Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory (positiva hacia abajo)."
resource: "/data/datapackage.yaml#gcmt_moment_tensors/profundidad_km"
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
  at: "2026-12-25T11:44:15Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/tensores_momento_gcmt.md
---

# Profundidad Focal (`profundidad_km`)

Valores fijos frecuentes como `10.0 km` o `33.0 km` suelen indicar profundidades restringidas por defecto cuando la geometría de estaciones cercanas es insuficiente; en la consolidación multiagencia se comparan contra soluciones regionales y relocalizadas.[^fuente-oficial]

El tipo físico, formato y restricciones residen exclusivamente en [`gcmt_moment_tensors.schema.json`](../data/gcmt_moment_tensors.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.
[^fuente-oficial]: Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory, https://www.globalcmt.org/CMTfiles.html.
