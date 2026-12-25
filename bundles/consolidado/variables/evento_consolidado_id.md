---
type: Variable
title: "Identificador de Evento Consolidado (`evento_consolidado_id`)"
description: "Clave primaria determinística que agrupa todas las soluciones multiagencia de un mismo evento físico."
resource: "/data/datapackage.yaml#sismos_consolidado/evento_consolidado_id"
tags:
  - variable
  - consolidado
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package del Catálogo Sísmico Consolidado"
  - id: regla-consolidacion
    resource: "/rules/metodologia_consolidacion_y_atribucion.md"
    title: "Metodología de Consolidación, Deduplicación y Atribución Multiagencia"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-25T11:44:26Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismos_consolidado.md
---

# Identificador de Evento Consolidado (`evento_consolidado_id`)

Clave primaria determinística que agrupa todas las soluciones multiagencia de un mismo evento físico.[^regla-consolidacion]

El tipo físico y las restricciones residen exclusivamente en [`sismos_consolidado.schema.json`](../data/sismos_consolidado.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico en `/data/datapackage.yaml`.
[^regla-consolidacion]: Regla metodológica en `/rules/metodologia_consolidacion_y_atribucion.md`.
