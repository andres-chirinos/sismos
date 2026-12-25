---
type: Variable
title: "Profundidad Focal (`profundidad_km`)"
description: "Profundidad hipocentral en kilómetros reportada por U.S. Geological Survey (USGS) — Earthquake Hazards Program (positiva hacia abajo)."
resource: "/data/datapackage.yaml#fdsn_events/profundidad_km"
tags:
  - variable
  - usgs
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — USGS ComCat (EE.UU.)"
  - id: fuente-oficial
    resource: "https://earthquake.usgs.gov/fdsnws/event/1/"
    title: "U.S. Geological Survey (USGS) — Earthquake Hazards Program"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-25T11:44:15Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/eventos_sismicos.md
---

# Profundidad Focal (`profundidad_km`)

Valores fijos frecuentes como `10.0 km` o `33.0 km` suelen indicar profundidades restringidas por defecto cuando la geometría de estaciones cercanas es insuficiente; en la consolidación multiagencia se comparan contra soluciones regionales y relocalizadas.[^fuente-oficial]

El tipo físico, formato y restricciones residen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.
[^fuente-oficial]: U.S. Geological Survey (USGS) — Earthquake Hazards Program, https://earthquake.usgs.gov/fdsnws/event/1/.
