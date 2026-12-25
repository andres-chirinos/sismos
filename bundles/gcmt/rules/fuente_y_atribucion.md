---
type: Rule
title: "Fuente, Licencia y Reglas de Atribución"
description: "Regla de procedencia, licencia (CC-BY-4.0) y atribución obligatoria para los datos sísmicos de Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory."
tags:
  - rule
  - atribucion
  - licencia
  - gcmt
  - "TLP:CLEAR"
sources:
  - id: fuente-oficial
    resource: "https://www.globalcmt.org/CMTfiles.html"
    title: "Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory"
  - id: licencia-oficial
    resource: "https://www.globalcmt.org/CMTcite.html"
    title: "Licencia / Términos (CC-BY-4.0)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-25T11:44:15Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/tensores_momento_gcmt.md
---

# Fuente, Licencia y Reglas de Atribución

Este bundle se construye exclusivamente mediante consultas abiertas al servicio oficial de **Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory** (`https://www.ldeo.columbia.edu/~gcmt/projects/CMT/catalog/jan76_dec25.ndk.gz`).[^fuente-oficial]

## Condiciones de Uso y Atribución

- **Licencia declarada:** `CC-BY-4.0`.[^licencia-oficial]
- **Atribución obligatoria por evento:** `Global CMT Project (Dziewonski et al., 1981; Ekström et al., 2012), https://www.globalcmt.org/` (preservada en la columna `atribucion_texto` y propagada automáticamente al catálogo maestro `bundles/consolidado`).
- **Cuadrante geográfico:** `[-75.0, -28.0, -52.0, -5.0]` (cuadrante extendido de ~500 km alrededor de Bolivia).
- **Filtro de magnitud:** Incluye todas las soluciones de tensor de momento centroide publicadas por Global CMT (`jan76_dec25.ndk.gz` + `qcmt.ndk`) en el cuadrante desde 2009.

[^fuente-oficial]: Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory, https://www.globalcmt.org/CMTfiles.html.
[^licencia-oficial]: Referencia de licencia y términos de uso (CC-BY-4.0), https://www.globalcmt.org/CMTcite.html.
