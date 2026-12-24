---
type: Classification
title: "Agencias Sísmicas y Atribución Institucional"
description: "Tabla controlada normalizada (3FN) que documenta los 8 bundles fuente que alimentan el catálogo consolidado, su licencia SPDX, estado de extracción, plantilla de enlace por evento y cita de atribución obligatoria."
resource: "/classifications/agencias_atribucion.csv"
tags:
  - classification
  - atribucion
  - licencias
  - agencias
  - "TLP:CLEAR"
sources:
  - id: repo-bundles
    resource: "https://github.com/andres-chirinos/sismos/blob/main/bundles.yaml"
    title: "Registro Maestro de Bundles ODKN (bundles.yaml)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:42:32Z"
x-odkn:
  contracts:
    - path: /classifications/agencias_atribucion.schema.json
      sha256: 9fb25b006305296586c69efcbd1cada2b0a5bb2b8e19570a579e86b6671633c4
      standard: tableschema/2.0
  distributions:
    - path: /classifications/agencias_atribucion.csv
      sha256: 8e0e5e8c5ebaea1d0485ce74e361e38b01da338c7f6aad47f042605293b3128a
      media_type: text/csv
      format: csv
      byte_size: 2669
  relations:
    - predicate: skos:related
      path: /datasets/sismos_consolidado.md
    - predicate: skos:related
      path: /datasets/sismos_fuentes_enlace.md
---

# Agencias Sísmicas y Atribución Institucional

Clasificación controlada en tercera forma normal (`8` agencias/bundles) que evita la repetición redundante de cadenas largas de atribución y plantillas URL en las `112k+` filas de [Tabla Puente de Enlace y Atribución por Fuente](../datasets/sismos_fuentes_enlace.md), preservando trazabilidad completa al unirse por `agencia_codigo`.[^repo-bundles]

[^repo-bundles]: Registro maestro de bundles en `bundles.yaml` de `andres-chirinos/sismos`.
