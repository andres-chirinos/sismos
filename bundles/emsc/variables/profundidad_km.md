---
type: Variable
title: "Profundidad Focal (`profundidad_km`)"
description: "Profundidad hipocentral en kilómetros reportada por European-Mediterranean Seismological Centre (EMSC / CSEM) (positiva hacia abajo)."
resource: "/data/datapackage.yaml#fdsn_events/profundidad_km"
tags:
  - variable
  - emsc
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — EMSC / CSEM SeismicPortal (Europa)"
  - id: fuente-oficial
    resource: "https://www.seismicportal.eu/fdsn-wsevent.html"
    title: "European-Mediterranean Seismological Centre (EMSC / CSEM)"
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
[^fuente-oficial]: European-Mediterranean Seismological Centre (EMSC / CSEM), https://www.seismicportal.eu/fdsn-wsevent.html.
