---
type: Rule
title: "Fuente, Licencia y Reglas de Atribución"
description: "Regla de procedencia, licencia (CC-BY-4.0) y atribución obligatoria para los datos sísmicos de Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436)."
tags:
  - rule
  - atribucion
  - licencia
  - csn_cl
  - "TLP:CLEAR"
sources:
  - id: fuente-oficial
    resource: "https://zenodo.org/records/13146436"
    title: "Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436)"
  - id: licencia-oficial
    resource: "https://creativecommons.org/licenses/by/4.0/"
    title: "Licencia / Términos (CC-BY-4.0)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:32:02Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/eventos_sismicos.md
---

# Fuente, Licencia y Reglas de Atribución

Este bundle se construye exclusivamente mediante consultas abiertas al servicio oficial de **Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436)** (`https://zenodo.org/api/records/13146436`).[^fuente-oficial]

## Condiciones de Uso y Atribución

- **Licencia declarada:** `CC-BY-4.0`.[^licencia-oficial]
- **Atribución obligatoria por evento:** `Centro Sismológico Nacional (CSN, Universidad de Chile) — Chilean Seismic Catalogue 1982–mid-2020, Potin & Ruiz, Zenodo DOI 10.5281/zenodo.13146436 (CC BY 4.0)` (preservada en la columna `atribucion_texto` y propagada automáticamente al catálogo maestro `bundles/consolidado`).
- **Cuadrante geográfico:** `[-75.0, -28.0, -52.0, -5.0]` (cuadrante extendido de ~500 km alrededor de Bolivia).
- **Filtro de magnitud:** Archivo histórico relocalizado cerrado (`2009–2020`, `M >= 3.0`) en `[-75.0, -28.0, -52.0, -5.0]`; para 2021–presente las soluciones CSN llegan vía `bundles/emsc` y `bundles/isc`.

[^fuente-oficial]: Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436), https://zenodo.org/records/13146436.
[^licencia-oficial]: Referencia de licencia y términos de uso (CC-BY-4.0), https://creativecommons.org/licenses/by/4.0/.
