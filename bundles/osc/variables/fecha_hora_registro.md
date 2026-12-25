---
type: Variable
title: "Fecha y Hora de Registro (`fecha_hora_registro`)"
description: "Definición semántica Contract-First del campo fecha_hora_registro como instante local (America/La_Paz) de ocurrencia del sismo y advertencias de continuidad temporal."
resource: "/data/datapackage.yaml#sismology/fecha_hora_registro"
tags:
  - variable
  - sismologia
  - temporal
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
  at: "2026-12-24T20:15:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /datasets/sismologia_bolivia_historica.md
---

# Fecha y Hora de Registro (`fecha_hora_registro`)

Representa el instante de ocurrencia del evento sísmico reportado por el Observatorio San Calixto en hora oficial de Bolivia (`America/La_Paz`, UTC-4) dentro de [Sismología de Bolivia](../datasets/sismologia_bolivia.md) y [Catálogo Histórico Congelado](../datasets/sismologia_bolivia_historica.md).[^contrato-dp]

El tipo físico y el patrón de formato viven exclusivamente en [sismology.schema.json](../data/sismology.schema.json) (cadena con regex `YYYY-MM-DD HH:MM:SS` para que [Fecha y Hora UTC (`fecha_hora_utc`)](fecha_hora_utc.md) sea la única columna temporal perfilada por `odkn profile`) y en [sismology_historica.schema.json](../data/sismology_historica.schema.json) (donde sí es la columna `datetime` canónica).[^contrato-dp]

## Advertencias Semánticas y Longitudinales

- **Quiebre de volumen en 2016:** Entre `2009` y `2015` el catálogo contiene entre `28` y `59` eventos anuales, mientras que entre `2016` y `2025` el volumen asciende a `322–463` registros por año (`473` en `2026` hasta el `2026-12-21` en `sismology_historica`) debido a mejoras de cobertura instrumental y publicación digital del OSC, no a un salto geofísico real.[^regimenes-osc]
- **Participación en la clave física de deduplicación:** Junto con `latitud`, `longitud` y `magnitud`, este campo conforma la clave natural utilizada para eliminar boletines republicados según [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md).[^regimenes-osc]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico de `sismology` y `sismology_historica`.
[^regimenes-osc]: Diagnóstico del salto de cobertura de 2016 y clave temporal en `/rules/regimenes_historicos_osc.md`.
