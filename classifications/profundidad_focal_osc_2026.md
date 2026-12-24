---
type: Classification
title: "Categorías de Profundidad Focal — OSC 2026"
description: "Lista controlada de estratificación hipocentral publicada en la leyenda del mapa /sismicidad/ del portal WordPress del Observatorio San Calixto desde diciembre de 2026 (0–75, 75–350 y >350 km)."
resource: "/classifications/profundidad_focal_osc_2026.csv"
tags:
  - clasificador
  - sismologia
  - profundidad
  - osc-2026
  - "TLP:CLEAR"
sources:
  - id: dp-clasificaciones
    resource: "/classifications/datapackage.yaml"
    title: "Data Package de Clasificaciones de Referencia — Sismología de Bolivia"
  - id: osc-sismicidad
    resource: "https://osc.org.bo/sismicidad/"
    title: "Observatorio San Calixto — Mapa de Sismicidad (WordPress 2026)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T19:00:00Z"
x-odkn:
  metadata:
    - path: /classifications/datapackage.yaml
      sha256: 447fe2203087c8c1d4d3bb7f0c333162c96d920b6fe1ef80e9dacd9253287a83
      standard: datapackage/2.0
  contracts:
    - path: /classifications/profundidad_focal_osc_2026.schema.json
      sha256: cc8962bb658e3c4589d4912e02364280fbde97b912d6dbecb4102615caa46c5d
      standard: tableschema/2.0
  distributions:
    - path: /classifications/profundidad_focal_osc_2026.csv
      sha256: f59e244112ad9cca781c0c423c258379463e60ffbd8f6ae2f3cdd270561fedcb
      media_type: text/csv
      format: csv
      byte_size: 651
  relations:
    - predicate: skos:related
      path: /concepts/profundidad_focal.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_categorias.md
    - predicate: skos:related
      path: /crosswalks/profundidad_70_300_a_osc_75_350.md
---

# Categorías de Profundidad Focal — OSC 2026

Lista controlada que documenta los umbrales de profundidad hipocentral introducidos en la leyenda del mapa `/sismicidad/` del portal WordPress del Observatorio San Calixto a partir del `2026-12-16` (`Superficial 0 - 75 km`, `Intermedio 75 - 350 km` y `Profundo > 350 km`, resueltos por la función JavaScript `getColorProfundidad(prof)` como `<= 75`, `<= 350` y `> 350`).[^dp-clasificaciones][^osc-sismicidad]

## Contrato y Relación con la Clasificación Estándar

Los códigos (`superficial_osc`, `intermedio_osc`, `profundo_osc`), etiquetas, vigencias y notas técnicas residen exclusivamente en `profundidad_focal_osc_2026.csv` bajo el contrato [profundidad_focal_osc_2026.schema.json](profundidad_focal_osc_2026.schema.json), sin duplicación tabular en Markdown.[^dp-clasificaciones]

Esta lista convive sin sobrescribir la clasificación sismológica histórica [Categorías de Profundidad Focal](profundidad_focal_categorias.md) (`< 70 / 70–<300 / >= 300 km`). Para el mapeo direccional, los pesos geométricos de referencia y la advertencia obligatoria de reclasificar directamente cuando exista `profundidad` numérica, consulte [Crosswalk de Profundidad Focal: 70/300 km a OSC 75/350 km](../crosswalks/profundidad_70_300_a_osc_75_350.md), la regla [Cambio de Umbrales de Profundidad Focal del Portal OSC 2026](../rules/cambio_umbrales_profundidad_osc_2026.md) y el concepto [Profundidad Focal](../concepts/profundidad_focal.md).

[^dp-clasificaciones]: Data Package (`/classifications/datapackage.yaml`) y Table Schema de `profundidad_focal_osc_2026.csv`.
[^osc-sismicidad]: Observatorio San Calixto (OSC), mapa interactivo de sismicidad y leyenda de profundidades (`getColorProfundidad`), https://osc.org.bo/sismicidad/.
