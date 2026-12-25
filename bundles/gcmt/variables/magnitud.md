---
type: Variable
title: "Magnitud Sísmica (`magnitud`)"
description: "Magnitud sísmica preferida reportada por Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory, acompañada por su escala explícita en `tipo_magnitud`."
resource: "/data/datapackage.yaml#gcmt_moment_tensors/magnitud"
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

# Magnitud Sísmica (`magnitud`)

Debe interpretarse siempre junto con `tipo_magnitud` (`Mw`, `mb`, `ML`, `Me`), dado que existen diferencias sistemáticas entre escalas locales y magnitud de momento.[^fuente-oficial]

El tipo físico, formato y restricciones residen exclusivamente en [`gcmt_moment_tensors.schema.json`](../data/gcmt_moment_tensors.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.
[^fuente-oficial]: Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory, https://www.globalcmt.org/CMTfiles.html.
