---
type: Variable
title: "Enlace de Detalle (`enlace_detalle`)"
description: "Definición semántica Contract-First del campo enlace_detalle como URL canónica actual en WordPress y su comportamiento ante republicaciones."
resource: "/data/datapackage.yaml#sismology/enlace_detalle"
tags:
  - variable
  - sismologia
  - identificador
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: regimenes-osc
    resource: "/rules/regimenes_historicos_osc.md"
    title: "Regímenes Históricos y Advertencias de Calidad del Catálogo OSC"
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

# Enlace de Detalle (`enlace_detalle`)

Identifica cada fila de [Sismología de Bolivia (Catálogo Activo)](../datasets/sismologia_bolivia.md) y [Catálogo Histórico Congelado](../datasets/sismologia_bolivia_historica.md) mediante la URL vigente del portal WordPress del Observatorio San Calixto (`https://osc.org.bo/detalle-sismo/?ID=<id_evento>`).[^contrato-dp][^migracion-wp] La URL previa de Joomla se conserva en [Enlace de Detalle Legado (`enlace_detalle_legado`)](enlace_detalle_legado.md).

Su formato y restricciones de clave única se definen exclusivamente en [sismology.schema.json](../data/sismology.schema.json).[^contrato-dp]

## Advertencias Semánticas y Longitudinales

- **Unicidad de boletín frente a unicidad física:** Aunque `enlace_detalle` es único en todas las `4,777` filas de `sismology_historica` y las `4,812` filas de `sismology` activo, el portal del OSC ha republicado el mismo evento físico bajo distintos parámetros `ID=` en `18` grupos exactos (`37` filas totales, `19` filas redundantes).[^regimenes-osc]
- **Criterio de desempate en deduplicación:** Para conteos de eventos físicos, conserve el registro con el mayor `id_evento` (equivalente a mayor `enlace_detalle` numérico) dentro de cada tupla `(fecha_hora_registro, latitud, longitud, magnitud)` conforme a [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md).[^regimenes-osc]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico de `sismology`.
[^regimenes-osc]: Diagnóstico de boletines duplicados con distinto parámetro `ID=` en `/rules/regimenes_historicos_osc.md`.
[^migracion-wp]: Cambio de ruta URL Joomla a WordPress en `/rules/migracion_portal_wordpress_2026.md`.
