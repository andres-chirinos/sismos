---
type: Variable
title: "Identificador de Evento de Agencia (`evento_id_agencia`)"
description: "Clave primaria opaca asignada por European-Mediterranean Seismological Centre (EMSC / CSEM) para trazar y atribuir cada evento en cruces multiagencia."
resource: "/data/datapackage.yaml#fdsn_events/evento_id_agencia"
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
  at: "2026-12-24T23:32:02Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/eventos_sismicos.md
---

# Identificador de Evento de Agencia (`evento_id_agencia`)

Identifica de forma única e inmutable cada solución sísmica dentro de este catálogo fuente, preservando la trazabilidad directa hacia el servicio oficial en `url_evento`.[^fuente-oficial]

El tipo físico, formato y restricciones residen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.
[^fuente-oficial]: European-Mediterranean Seismological Centre (EMSC / CSEM), https://www.seismicportal.eu/fdsn-wsevent.html.
