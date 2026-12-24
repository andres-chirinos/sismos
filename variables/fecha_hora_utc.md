---
type: Variable
title: "Fecha y Hora UTC (`fecha_hora_utc`)"
description: "Instante de ocurrencia del evento sísmico en Tiempo Universal Coordinado (UTC), columna temporal canónica en los datasets activos sismology y sismology_preliminar."
resource: "/data/datapackage.yaml#sismology/fecha_hora_utc"
tags:
  - variable
  - sismologia
  - temporal
  - utc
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
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /datasets/sismologia_preliminar.md
---

# Fecha y Hora UTC (`fecha_hora_utc`)

Marca temporal de origen del evento en Tiempo Universal Coordinado (`UTC`, `4` horas adelante de `America/La_Paz`), incorporada explícitamente por las fichas WordPress `/detalle-sismo/` y `/detalle-auto/`.[^contrato-dp][^migracion-wp]

Su definición física y formato (`datetime`, `%Y-%m-%d %H:%M:%S`) residen exclusivamente en [sismology.schema.json](../data/sismology.schema.json) y [sismology_preliminar.schema.json](../data/sismology_preliminar.schema.json).[^contrato-dp]

## Uso Canónico y Emparejamiento

- **Columna temporal única para perfilado:** Es la única columna `date`/`datetime` de [Sismología de Bolivia (Catálogo Activo)](../datasets/sismologia_bolivia.md) y [Detecciones Preliminares](../datasets/sismologia_preliminar.md), permitiendo que `odkn profile` emita `observed_temporal` de forma determinística.
- **Cruce con detecciones automáticas:** Sirve como eje temporal para el emparejamiento espacio-temporal en [Cruce Preliminares vs. Validados](../computations/cruce_preliminares_vs_validados.md).

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schemas físicos de `sismology` y `sismology_preliminar`.
[^migracion-wp]: Incorporación de marcas UTC en el portal WordPress en `/rules/migracion_portal_wordpress_2026.md`.
