---
type: Crosswalk
title: "Crosswalk de Profundidad Focal: 70/300 km a OSC 75/350 km"
description: "Tabla independiente de correspondencia direccional XKOS entre las categorías estándar (<70 / 70–<300 / >=300 km) y los umbrales del portal WordPress OSC 2026 (0–75 / 75–350 / >350 km) con pesos geométricos uniformes de referencia."
resource: "/crosswalks/profundidad_70_300_a_osc_75_350.csv"
tags:
  - crosswalk
  - xkos
  - profundidad
  - osc-2026
  - "TLP:CLEAR"
sources:
  - id: clf-estandar
    resource: "/classifications/profundidad_focal_categorias.md"
    title: "Categorías de Profundidad Focal (estándar <70 / 70–<300 / >=300 km)"
  - id: clf-osc-2026
    resource: "/classifications/profundidad_focal_osc_2026.md"
    title: "Categorías de Profundidad Focal — OSC 2026 (0–75 / 75–350 / >350 km)"
  - id: regla-umbrales
    resource: "/rules/cambio_umbrales_profundidad_osc_2026.md"
    title: "Cambio de Umbrales de Profundidad Focal del Portal OSC 2026"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T19:00:00Z"
x-odkn:
  contracts:
    - path: /crosswalks/profundidad_70_300_a_osc_75_350.schema.json
      sha256: f57926d0ea79505f12891cd6cdaaae3fb6647272525dac8a5faf26cc6e1dd667
      standard: tableschema/2.0
  distributions:
    - path: /crosswalks/profundidad_70_300_a_osc_75_350.csv
      sha256: 0844185ec9c29defe6ecb63836dfa067636e5af9f5741b72480c97147c2e3bfc
      media_type: text/csv
      format: csv
      byte_size: 551
  lineage:
    - relation: prov:used
      path: /classifications/profundidad_focal_categorias.md
      title: "Clasificación origen: Categorías de Profundidad Focal (<70 / 70–<300 / >=300 km)"
    - relation: prov:used
      path: /classifications/profundidad_focal_osc_2026.md
      title: "Clasificación destino: Categorías de Profundidad Focal — OSC 2026 (0–75 / 75–350 / >350 km)"
    - relation: prov:used
      path: /rules/cambio_umbrales_profundidad_osc_2026.md
      title: "Regla metodológica de transición de umbrales y advertencias estadísticas"
---

# Crosswalk de Profundidad Focal: 70/300 km a OSC 75/350 km

Correspondencia longitudinal direccional (`valid_from: 2026-12-16`) que conecta la clasificación sismológica histórica [Categorías de Profundidad Focal](../classifications/profundidad_focal_categorias.md) con el nuevo esquema del portal WordPress [Categorías de Profundidad Focal — OSC 2026](../classifications/profundidad_focal_osc_2026.md) sin mutar ninguna clasificación previa.[^clf-estandar][^clf-osc-2026]

## Estructura y Contrato

Las cinco filas de correspondencia (`N:1` para `superficial -> superficial_osc`, y divisiones `1:N` con pesos `0.021739 + 0.978261 = 1.000000` para `intermedio` y `0.125000 + 0.875000 = 1.000000` para `profundo`) viven exclusivamente en `profundidad_70_300_a_osc_75_350.csv` bajo el contrato [profundidad_70_300_a_osc_75_350.schema.json](profundidad_70_300_a_osc_75_350.schema.json).[^regla-umbrales]

## Advertencia de Uso

Los pesos de este crosswalk son fracciones de **solapamiento geométrico uniforme** sobre el dominio `[0, 700]` km del selector `/sismicidad/` del OSC; **no** representan conteos ni distribuciones empíricas de sismos y **no** deben aplicarse a tasas, medianas ni porcentajes. Cuando exista `profundidad` numérica (km), reclasifique directamente con los umbrales exactos descritos en [Cambio de Umbrales de Profundidad Focal del Portal OSC 2026](../rules/cambio_umbrales_profundidad_osc_2026.md).[^regla-umbrales]

[^clf-estandar]: Clasificación origen `/classifications/profundidad_focal_categorias.md`.
[^clf-osc-2026]: Clasificación destino `/classifications/profundidad_focal_osc_2026.md`.
[^regla-umbrales]: Regla `/rules/cambio_umbrales_profundidad_osc_2026.md` con deducción geométrica y restricciones estadísticas.
