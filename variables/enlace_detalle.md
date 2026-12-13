---
type: Variable
title: "Enlace de Detalle (`enlace_detalle`)"
description: "Definición semántica Contract-First del campo enlace_detalle como identificador canónico de boletín del OSC y su comportamiento ante republicaciones."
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
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
---

# Enlace de Detalle (`enlace_detalle`)

Identifica cada fila de [Sismología de Bolivia](../datasets/sismologia_bolivia.md) mediante la URL oficial del boletín individual emitido por el portal del Observatorio San Calixto, sirviendo como puente de trazabilidad directa hacia el reporte fuente.[^contrato-dp]

Su formato y restricciones de clave primaria se definen exclusivamente en [sismology.schema.json](../data/sismology.schema.json).[^contrato-dp]

## Advertencias Semánticas y Longitudinales

- **Unicidad de boletín frente a unicidad física:** Aunque `enlace_detalle` es único en todas las `4,764` filas del catálogo, el portal del OSC ha republicado el mismo evento físico bajo distintos parámetros `ID=` en `18` grupos exactos (`37` filas totales, `19` filas redundantes).[^regimenes-osc]
- **Criterio de desempate en deduplicación:** Para conteos de eventos físicos, conserve el registro con el mayor `enlace_detalle` dentro de cada tupla `(fecha_hora_registro, latitud, longitud, magnitud)` conforme a [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md).[^regimenes-osc]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico de `sismology`.
[^regimenes-osc]: Diagnóstico de boletines duplicados con distinto parámetro `ID=` en `/rules/regimenes_historicos_osc.md`.
