---
type: Variable
title: "Profundidad Preferida (`profundidad_preferida_km`)"
description: "Profundidad focal en kilómetros de la solución hipocentral preferida (`ISC > CSN reloc > OSC > USGS > GFZ > EMSC > USP-BR > GCMT`)."
resource: "/data/datapackage.yaml#sismos_consolidado/profundidad_preferida_km"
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

# Profundidad Preferida (`profundidad_preferida_km`)

Profundidad focal en kilómetros de la solución hipocentral preferida (`ISC > CSN reloc > OSC > USGS > GFZ > EMSC > USP-BR > GCMT`).[^regla-consolidacion]

El tipo físico y las restricciones residen exclusivamente en [`sismos_consolidado.schema.json`](../data/sismos_consolidado.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico en `/data/datapackage.yaml`.
[^regla-consolidacion]: Regla metodológica en `/rules/metodologia_consolidacion_y_atribucion.md`.
