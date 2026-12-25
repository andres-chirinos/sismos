---
type: Variable
title: "Identificador de Evento de Agencia (`evento_id_agencia`)"
description: "Clave primaria opaca asignada por Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR para trazar y atribuir cada evento en cruces multiagencia."
resource: "/data/datapackage.yaml#fdsn_events/evento_id_agencia"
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
  at: "2026-12-25T21:28:05Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/eventos_sismicos.md
---

# Identificador de Evento de Agencia (`evento_id_agencia`)

Identifica de forma única e inmutable cada solución sísmica dentro de este catálogo fuente, preservando la trazabilidad directa hacia el servicio oficial en `url_evento`.[^fuente-oficial]

El tipo físico, formato y restricciones residen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.
[^fuente-oficial]: Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR, https://moho.iag.usp.br/rq/event.
