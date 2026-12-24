---
type: Variable
title: "Identificador de Evento (`id_evento`)"
description: "Clave primaria entera asignada por el Observatorio San Calixto a cada boletín sísmico validado, compartida entre el catálogo histórico Joomla y el portal WordPress."
resource: "/data/datapackage.yaml#sismology/id_evento"
tags:
  - variable
  - sismologia
  - identificador
  - clave-primaria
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
      path: /datasets/sismologia_bolivia_historica.md
---

# Identificador de Evento (`id_evento`)

Clave primaria entera (`ID=` del portal OSC) que identifica cada registro validado en [Sismología de Bolivia (Catálogo Activo)](../datasets/sismologia_bolivia.md) (`ID=1..5605`) y [Catálogo Histórico Congelado](../datasets/sismologia_bolivia_historica.md) (`ID=1..5602`).[^contrato-dp][^migracion-wp]

Las restricciones físicas residen exclusivamente en [sismology.schema.json](../data/sismology.schema.json).[^contrato-dp]

## Rol en Integración y Deduplicación

- **Llave de unión entre portales:** Sirve como clave de `FULL OUTER JOIN` en [Catálogo Sísmico Unificado](../computations/catalogo_sismico_unificado.md), conservando `4,775` registros coincidentes, `2` retirados en vivo (`5537`, `5539`) y `37` solo activos (`4,814` totales).[^migracion-wp]
- **Unicidad de registro vs. unicidad física:** La secuencia numérica presenta huecos naturales y `18` pares/grupos de republicación física con distinto `id_evento`; para conteos físicos aplique [Deduplicación y Filtro Espacial](../rules/deduplicacion_y_filtro_espacial.md).

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/sismology.schema.json`.
[^migracion-wp]: Continuidad de `id_evento` y diferencias Joomla vs. WordPress en `/rules/migracion_portal_wordpress_2026.md`.
