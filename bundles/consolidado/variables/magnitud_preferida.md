---
type: Variable
title: "Magnitud Preferida (`magnitud_preferida`)"
description: "Magnitud seleccionada según la jerarquía científica (`GCMT Mw > GFZ > USGS > ISC > OSC > CSN > EMSC > USP-BR`)."
resource: "/data/datapackage.yaml#sismos_consolidado/magnitud_preferida"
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
  at: "2026-12-24T23:42:32Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismos_consolidado.md
---

# Magnitud Preferida (`magnitud_preferida`)

Magnitud seleccionada según la jerarquía científica (`GCMT Mw > GFZ > USGS > ISC > OSC > CSN > EMSC > USP-BR`).[^regla-consolidacion]

El tipo físico y las restricciones residen exclusivamente en [`sismos_consolidado.schema.json`](../data/sismos_consolidado.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico en `/data/datapackage.yaml`.
[^regla-consolidacion]: Regla metodológica en `/rules/metodologia_consolidacion_y_atribucion.md`.
