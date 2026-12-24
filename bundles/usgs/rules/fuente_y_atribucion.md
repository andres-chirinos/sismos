---
type: Rule
title: "Fuente, Licencia y Reglas de Atribución"
description: "Regla de procedencia, licencia (CC0-1.0) y atribución obligatoria para los datos sísmicos de U.S. Geological Survey (USGS) — Earthquake Hazards Program."
tags:
  - rule
  - atribucion
  - licencia
  - usgs
  - "TLP:CLEAR"
sources:
  - id: fuente-oficial
    resource: "https://earthquake.usgs.gov/fdsnws/event/1/"
    title: "U.S. Geological Survey (USGS) — Earthquake Hazards Program"
  - id: licencia-oficial
    resource: "https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits"
    title: "Licencia / Términos (CC0-1.0)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:46:12Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/eventos_sismicos.md
---

# Fuente, Licencia y Reglas de Atribución

Este bundle se construye exclusivamente mediante consultas abiertas al servicio oficial de **U.S. Geological Survey (USGS) — Earthquake Hazards Program** (`https://earthquake.usgs.gov/fdsnws/event/1/query`).[^fuente-oficial]

## Condiciones de Uso y Atribución

- **Licencia declarada:** `CC0-1.0`.[^licencia-oficial]
- **Atribución obligatoria por evento:** `U.S. Geological Survey (USGS) Earthquake Hazards Program — ComCat Catalog (Public Domain)` (preservada en la columna `atribucion_texto` y propagada automáticamente al catálogo maestro `bundles/consolidado`).
- **Cuadrante geográfico:** `[-75.0, -28.0, -52.0, -5.0]` (cuadrante extendido de ~500 km alrededor de Bolivia).
- **Filtro de magnitud:** Sin filtro mínimo adicional (todos los eventos USGS ComCat en el cuadrante desde 2009).

[^fuente-oficial]: U.S. Geological Survey (USGS) — Earthquake Hazards Program, https://earthquake.usgs.gov/fdsnws/event/1/.
[^licencia-oficial]: Referencia de licencia y términos de uso (CC0-1.0), https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits.
