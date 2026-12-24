---
type: Variable
title: "Fecha de Sismograma (`fecha_sismograma`)"
description: "Fecha calendario del helicorder GIF diario en hora de Bolivia (America/La_Paz), columna temporal canónica de registros_helicorders."
resource: "/data/datapackage.yaml#registros_helicorders/fecha_sismograma"
tags:
  - variable
  - sismologia
  - helicorders
  - temporal
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: migracion-wp
    resource: "/rules/migracion_portal_wordpress_2026.md"
    title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/registros_helicorders.md
---

# Fecha de Sismograma (`fecha_sismograma`)

Indica el día calendario (formato `YYYY-MM-DD`, hora de Bolivia `America/La_Paz`) al que corresponde el sismograma GIF referenciado en [Registros Diarios de Helicorders](../datasets/registros_helicorders.md).[^contrato-dp]

Es la única columna de tipo `date` en [registros_helicorders.schema.json](../data/registros_helicorders.schema.json), permitiendo que `odkn profile` calcule `observed_temporal`.[^contrato-dp]

## Comportamiento de la Ventana Móvil

El servidor del OSC expone típicamente `8` días móviles por estación, aunque `SOEV` sirve ocasionalmente un noveno día (`2026-12-16` en la captura inicial, con `Last-Modified: Fri, 18 Dec 2026 01:03:46 GMT`).[^migracion-wp] La política *append-only* conserva las fechas previas una vez que salen de la ventana del portal.

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/registros_helicorders.schema.json`.
[^migracion-wp]: Detalles de la ventana móvil y excepción `SOEV` en `/rules/migracion_portal_wordpress_2026.md`.
