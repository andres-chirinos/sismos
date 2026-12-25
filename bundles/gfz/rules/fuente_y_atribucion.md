---
type: Rule
title: "Fuente, Licencia y Reglas de Atribución"
description: "Regla de procedencia, licencia (CC-BY-4.0) y atribución obligatoria para los datos sísmicos de GFZ German Research Centre for Geosciences — GEOFON Program."
tags:
  - rule
  - atribucion
  - licencia
  - gfz
  - "TLP:CLEAR"
sources:
  - id: fuente-oficial
    resource: "https://geofon.gfz.de/fdsnws/event/1/"
    title: "GFZ German Research Centre for Geosciences — GEOFON Program"
  - id: licencia-oficial
    resource: "https://creativecommons.org/licenses/by/4.0/"
    title: "Licencia / Términos (CC-BY-4.0)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-25T21:28:05Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/eventos_sismicos.md
---

# Fuente, Licencia y Reglas de Atribución

Este bundle se construye exclusivamente mediante consultas abiertas al servicio oficial de **GFZ German Research Centre for Geosciences — GEOFON Program** (`https://geofon.gfz.de/fdsnws/event/1/query`).[^fuente-oficial]

## Condiciones de Uso y Atribución

- **Licencia declarada:** `CC-BY-4.0`.[^licencia-oficial]
- **Atribución obligatoria por evento:** `GFZ German Research Centre for Geosciences — GEOFON Seismic Catalog (CC BY 4.0)` (preservada en la columna `atribucion_texto` y propagada automáticamente al catálogo maestro `bundles/consolidado`).
- **Cuadrante geográfico:** `[-75.0, -28.0, -52.0, -5.0]` (cuadrante extendido de ~500 km alrededor de Bolivia).
- **Filtro de magnitud:** Sin filtro mínimo adicional (todos los eventos GFZ GEOFON en el cuadrante desde 2009).

[^fuente-oficial]: GFZ German Research Centre for Geosciences — GEOFON Program, https://geofon.gfz.de/fdsnws/event/1/.
[^licencia-oficial]: Referencia de licencia y términos de uso (CC-BY-4.0), https://creativecommons.org/licenses/by/4.0/.
