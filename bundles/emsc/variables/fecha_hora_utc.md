---
type: Variable
title: "Fecha y Hora de Origen UTC (`fecha_hora_utc`)"
description: "Marca temporal de origen en UTC (YYYY-MM-DD HH:MM:SS) utilizada como eje de sincronización y triangulación multiagencia en European-Mediterranean Seismological Centre (EMSC / CSEM)."
resource: "/data/datapackage.yaml#fdsn_events/fecha_hora_utc"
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
  at: "2026-12-25T21:28:05Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/eventos_sismicos.md
---

# Fecha y Hora de Origen UTC (`fecha_hora_utc`)

Constituye la columna temporal canónica única del esquema tabular para compatibilidad con `odkn profile` y sirve como eje principal de emparejamiento espacio-temporal con los demás bundles del catálogo.[^fuente-oficial]

El tipo físico, formato y restricciones residen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.
[^fuente-oficial]: European-Mediterranean Seismological Centre (EMSC / CSEM), https://www.seismicportal.eu/fdsn-wsevent.html.
