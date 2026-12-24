---
type: Variable
title: "Fecha de Publicación (`fecha_publicacion`)"
description: "Fecha de referencia o emisión disponible para informes sísmicos y boletines especiales en publicaciones_osc, columna temporal canónica del dataset."
resource: "/data/datapackage.yaml#publicaciones_osc/fecha_publicacion"
tags:
  - variable
  - publicaciones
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
      path: /datasets/publicaciones_osc.md
---

# Fecha de Publicación (`fecha_publicacion`)

Fecha de referencia o emisión en formato `YYYY-MM-DD` para los documentos con fecha exacta dentro de [Publicaciones y Documentación del OSC](../datasets/publicaciones_osc.md).[^contrato-dp]

Es la única columna de tipo `date` en [publicaciones_osc.schema.json](../data/publicaciones_osc.schema.json), garantizando la emisión de `observed_temporal` por `odkn profile`.[^contrato-dp]

## Cobertura Parcial Esperada y Nota Editorial

- Está poblada para los `68` `informe_sismico` (`2016-03-23` a `2026-10-21`) y los `4` `boletin_especial` (`2016-09-09` a `2019-04-30`). Los boletines mensuales, anuales y documentos de normativa/prevención se identifican por `anio` (y `mes` en mensuales) y mantienen `fecha_publicacion` vacía.
- El boletín especial `bol_esp_2016_evento_sospechoso` registra `2016-09-09` conforme al encabezado y primera línea del PDF original (el cuerpo del texto contiene una errata editorial con el año `2017`).[^migracion-wp]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/publicaciones_osc.schema.json`.
[^migracion-wp]: Nota editorial de publicaciones en `/rules/migracion_portal_wordpress_2026.md`.
