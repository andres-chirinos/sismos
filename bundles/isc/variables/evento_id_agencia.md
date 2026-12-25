---
type: Variable
title: "Identificador de Evento de Agencia (`evento_id_agencia`)"
description: "Clave primaria opaca asignada por International Seismological Centre (ISC) para trazar y atribuir cada evento en cruces multiagencia."
resource: "/data/datapackage.yaml#fdsn_events/evento_id_agencia"
tags:
  - variable
  - isc
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — ISC Bulletin Relocalizado (Global)"
  - id: fuente-oficial
    resource: "https://www.isc.ac.uk/iscbulletin/"
    title: "International Seismological Centre (ISC)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-25T11:44:15Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/eventos_sismicos.md
---

# Identificador de Evento de Agencia (`evento_id_agencia`)

Identifica de forma única e inmutable cada solución sísmica dentro de este catálogo fuente, preservando la trazabilidad directa hacia el servicio oficial en `url_evento`.[^fuente-oficial]

El tipo físico, formato y restricciones residen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.
[^fuente-oficial]: International Seismological Centre (ISC), https://www.isc.ac.uk/iscbulletin/.
