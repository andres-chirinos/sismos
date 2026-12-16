---
type: Classification
title: "Categorías de Profundidad Focal"
description: "Lista controlada de estratificación hipocentral de eventos sísmicos (superficial, intermedio y profundo) conforme a criterios sismológicos estándar."
resource: "/classifications/profundidad_focal_categorias.csv"
tags:
  - clasificador
  - sismologia
  - profundidad
  - "TLP:CLEAR"
sources:
  - id: dp-clasificaciones
    resource: "/classifications/datapackage.yaml"
    title: "Data Package de Clasificaciones de Referencia — Sismología de Bolivia"
  - id: usgs-focal-depth
    resource: "https://earthquake.usgs.gov/learn/glossary/?term=focal%20depth"
    title: "USGS Earthquake Glossary: Focal depth"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
x-odkn:
  metadata:
    - path: /classifications/datapackage.yaml
      sha256: b34173176c5ea5b4c1716e2e196cdc91e4c09ebaec2549de6f4818bbf27ebf7f
      standard: datapackage/2.0
  contracts:
    - path: /classifications/profundidad_focal_categorias.schema.json
      sha256: 912eef81f48c8521f913927a4072c6d7c0fe46806acfb6d89094b7f55a02ffcf
      standard: tableschema/2.0
  distributions:
    - path: /classifications/profundidad_focal_categorias.csv
      sha256: 0ec1ddbc0054a0bfe881254ac855cb6340e3d883b265977df7ed54630f28d6e1
      media_type: text/csv
      format: csv
      byte_size: 499
  relations:
    - predicate: skos:related
      path: /concepts/profundidad_focal.md
---

# Categorías de Profundidad Focal

Lista controlada tabular que formaliza la clasificación estándar de profundidad hipocentral en tres rangos (`superficial`, `intermedio` y `profundo`) utilizada en sismología y aplicada al catálogo boliviano.[^dp-clasificaciones][^usgs-focal-depth]

## Contrato y Uso Analítico

Los códigos, etiquetas, vigencias y descripciones residen exclusivamente en `profundidad_focal_categorias.csv` y su contrato [profundidad_focal_categorias.schema.json](profundidad_focal_categorias.schema.json), sin duplicación en Markdown.[^dp-clasificaciones] Para la interpretación tectónica en Bolivia consulte [Profundidad Focal](../concepts/profundidad_focal.md) y para su vínculo con la columna numérica del catálogo revise [Profundidad (`profundidad`)](../variables/profundidad.md).

Cuando se clasifiquen registros históricos de la era `2009–2015` con valor nulo en profundidad numérica, siga la regla [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md) asignando explícitamente el código `sin_dato_numerico` mediante `LEFT JOIN`, tal como implementa [Filtro de Sismos en Bolivia con Clasificación de Profundidad Focal](../computations/filtro_sismos_bolivia.md).

[^dp-clasificaciones]: Data Package (`/classifications/datapackage.yaml`) y Table Schema de `profundidad_focal_categorias.csv`.
[^usgs-focal-depth]: U.S. Geological Survey (USGS) Earthquake Glossary — Focal depth, https://earthquake.usgs.gov/learn/glossary/?term=focal%20depth.
