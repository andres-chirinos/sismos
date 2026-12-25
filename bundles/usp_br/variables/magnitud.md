---
type: Variable
title: "Magnitud Sísmica (`magnitud`)"
description: "Magnitud sísmica preferida reportada por Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR, acompañada por su escala explícita en `tipo_magnitud`."
resource: "/data/datapackage.yaml#fdsn_events/magnitud"
tags:
  - variable
  - usp_br
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — Centro de Sismologia da USP / RSBR (Brasil)"
  - id: fuente-oficial
    resource: "https://moho.iag.usp.br/rq/event"
    title: "Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-25T11:44:15Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/eventos_sismicos.md
---

# Magnitud Sísmica (`magnitud`)

Debe interpretarse siempre junto con `tipo_magnitud` (`Mw`, `mb`, `ML`, `Me`), dado que existen diferencias sistemáticas entre escalas locales y magnitud de momento.[^fuente-oficial]

El tipo físico, formato y restricciones residen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.
[^fuente-oficial]: Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR, https://moho.iag.usp.br/rq/event.
