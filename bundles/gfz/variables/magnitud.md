---
type: Variable
title: "Magnitud Sísmica (`magnitud`)"
description: "Magnitud sísmica preferida reportada por GFZ German Research Centre for Geosciences — GEOFON Program, acompañada por su escala explícita en `tipo_magnitud`."
resource: "/data/datapackage.yaml#fdsn_events/magnitud"
tags:
  - variable
  - gfz
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — GFZ GEOFON + Red IPOC (Europa)"
  - id: fuente-oficial
    resource: "https://geofon.gfz.de/fdsnws/event/1/"
    title: "GFZ German Research Centre for Geosciences — GEOFON Program"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:32:02Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/eventos_sismicos.md
---

# Magnitud Sísmica (`magnitud`)

Debe interpretarse siempre junto con `tipo_magnitud` (`Mw`, `mb`, `ML`, `Me`), dado que existen diferencias sistemáticas entre escalas locales y magnitud de momento.[^fuente-oficial]

El tipo físico, formato y restricciones residen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.
[^fuente-oficial]: GFZ German Research Centre for Geosciences — GEOFON Program, https://geofon.gfz.de/fdsnws/event/1/.
