---
type: Rule
title: "Fuente, Licencia y Reglas de Atribución"
description: "Regla de procedencia, licencia (CC-BY-4.0) y atribución obligatoria para los datos sísmicos de International Seismological Centre (ISC)."
tags:
  - rule
  - atribucion
  - licencia
  - isc
  - "TLP:CLEAR"
sources:
  - id: fuente-oficial
    resource: "https://www.isc.ac.uk/iscbulletin/"
    title: "International Seismological Centre (ISC)"
  - id: licencia-oficial
    resource: "https://www.fdsn.org/datacenters/detail/ISC/"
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

Este bundle se construye exclusivamente mediante consultas abiertas al servicio oficial de **International Seismological Centre (ISC)** (`https://www.isc.ac.uk/fdsnws/event/1/query`).[^fuente-oficial]

## Condiciones de Uso y Atribución

- **Licencia declarada:** `CC-BY-4.0`.[^licencia-oficial]
- **Atribución obligatoria por evento:** `International Seismological Centre (ISC) On-line Bulletin, https://doi.org/10.31905/D808B830` (preservada en la columna `atribucion_texto` y propagada automáticamente al catálogo maestro `bundles/consolidado`).
- **Cuadrante geográfico:** `[-75.0, -28.0, -52.0, -5.0]` (cuadrante extendido de ~500 km alrededor de Bolivia).
- **Filtro de magnitud:** Umbral operativo `minmagnitude >= 3.5` para mantener el boletín relocalizado compacto y centrado en eventos triangulables.

[^fuente-oficial]: International Seismological Centre (ISC), https://www.isc.ac.uk/iscbulletin/.
[^licencia-oficial]: Referencia de licencia y términos de uso (CC-BY-4.0), https://www.fdsn.org/datacenters/detail/ISC/.
