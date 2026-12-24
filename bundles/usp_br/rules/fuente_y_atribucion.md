---
type: Rule
title: "Fuente, Licencia y Reglas de Atribución"
description: "Regla de procedencia, licencia (CC-BY-4.0) y atribución obligatoria para los datos sísmicos de Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR."
tags:
  - rule
  - atribucion
  - licencia
  - usp_br
  - "TLP:CLEAR"
sources:
  - id: fuente-oficial
    resource: "https://moho.iag.usp.br/rq/event"
    title: "Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR"
  - id: licencia-oficial
    resource: "https://www.fdsn.org/datacenters/detail/USP/"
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

Este bundle se construye exclusivamente mediante consultas abiertas al servicio oficial de **Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR** (`https://moho.iag.usp.br/fdsnws/event/1/query`).[^fuente-oficial]

## Condiciones de Uso y Atribución

- **Licencia declarada:** `CC-BY-4.0`.[^licencia-oficial]
- **Atribución obligatoria por evento:** `Centro de Sismologia da USP / Rede Sismográfica Brasileira (RSBR) — FDSN Event Web Service` (preservada en la columna `atribucion_texto` y propagada automáticamente al catálogo maestro `bundles/consolidado`).
- **Cuadrante geográfico:** `[-75.0, -28.0, -52.0, -5.0]` (cuadrante extendido de ~500 km alrededor de Bolivia).
- **Filtro de magnitud:** Sin filtro mínimo adicional (todos los eventos USP/RSBR en el cuadrante desde 2009).

[^fuente-oficial]: Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR, https://moho.iag.usp.br/rq/event.
[^licencia-oficial]: Referencia de licencia y términos de uso (CC-BY-4.0), https://www.fdsn.org/datacenters/detail/USP/.
