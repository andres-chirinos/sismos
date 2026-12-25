---
type: Variable
title: "Fecha y Hora UTC Preferida (`fecha_hora_utc`)"
description: "Tiempo de origen UTC de la solución hipocentral preferida del evento consolidado."
resource: "/data/datapackage.yaml#sismos_consolidado/fecha_hora_utc"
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

# Fecha y Hora UTC Preferida (`fecha_hora_utc`)

Tiempo de origen UTC de la solución hipocentral preferida del evento consolidado.[^regla-consolidacion]

El tipo físico y las restricciones residen exclusivamente en [`sismos_consolidado.schema.json`](../data/sismos_consolidado.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico en `/data/datapackage.yaml`.
[^regla-consolidacion]: Regla metodológica en `/rules/metodologia_consolidacion_y_atribucion.md`.
