---
type: Variable
title: "Profundidad (`profundidad`)"
description: "Definición semántica Contract-First del campo profundidad numérica (km), relación con ambos esquemas de umbrales (estándar y OSC 2026) y tratamiento de nulos históricos."
resource: "/data/datapackage.yaml#sismology/profundidad"
tags:
  - variable
  - sismologia
  - profundidad
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: regimenes-osc
    resource: "/rules/regimenes_historicos_osc.md"
    title: "Regímenes Históricos y Advertencias de Calidad del Catálogo OSC"
  - id: cambio-umbrales
    resource: "/rules/cambio_umbrales_profundidad_osc_2026.md"
    title: "Cambio de Umbrales de Profundidad Focal del Portal OSC 2026"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /classifications/profundidad_focal_categorias.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_osc_2026.md
    - predicate: skos:related
      path: /crosswalks/profundidad_70_300_a_osc_75_350.md
    - predicate: skos:related
      path: /concepts/profundidad_focal.md
---

# Profundidad (`profundidad`)

Expresa la distancia vertical numérica en kilómetros desde la superficie terrestre hasta el hipocentro de cada evento en [Sismología de Bolivia](../datasets/sismologia_bolivia.md), correspondiendo al concepto de dominio [Profundidad Focal](../concepts/profundidad_focal.md).[^contrato-dp] Por tratarse de una magnitud física continua (km) y no de un código categórico, se relaciona mediante `skos:related` con ambos esquemas discretos y su crosswalk.

Las propiedades físicas de almacenamiento, nulabilidad y rango residen exclusivamente en [sismology.schema.json](../data/sismology.schema.json).[^contrato-dp]

## Dos Esquemas de Estratificación Focal

Existen dos clasificaciones controladas vigentes en el paquete, conectadas por el crosswalk [Profundidad Focal 70/300 a OSC 75/350](../crosswalks/profundidad_70_300_a_osc_75_350.md) y la regla [Cambio de Umbrales de Profundidad Focal OSC 2026](../rules/cambio_umbrales_profundidad_osc_2026.md):[^cambio-umbrales]

- [Categorías de Profundidad Focal (estándar)](../classifications/profundidad_focal_categorias.md): `< 70 km`, `70–<300 km` y `>= 300 km`.
- [Categorías de Profundidad Focal — OSC 2026](../classifications/profundidad_focal_osc_2026.md): `<= 75 km`, `(75, 350] km` y `> 350 km` (leyenda `/sismicidad/`).

Cuando exista valor numérico en `profundidad`, **reclasifique directamente** sobre los umbrales exactos sin utilizar pesos categóricos geométricos.[^cambio-umbrales]

## Advertencias Semánticas y Longitudinales

- **Era cualitativa `2009–2015`:** Existen `309` registros nulos en `sismology_historica` (`312` en `sismology` activo; `348` registros en total preservan calificadores `Profundidad:` en `observaciones`: los `312` con `profundidad` nula más `36` con valor numérico — `342` tras separador `|` y `6` al inicio del campo), porque los boletines originales del OSC reportaban categorías textuales (`Superficial km`, `Intermedio km`, `Profundo km`).[^regimenes-osc]
- **Prohibición de imputación silenciosa:** Conforme a [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md), los valores nulos **nunca** deben convertirse a `0` ni asignarse como `superficial`; deben conservarse explícitamente bajo el código `sin_dato_numerico`.[^regimenes-osc]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico de `sismology`.
[^regimenes-osc]: Diagnóstico de la era de profundidad cualitativa en `/rules/regimenes_historicos_osc.md`.
[^cambio-umbrales]: Transición entre cortes estándar y OSC 2026 en `/rules/cambio_umbrales_profundidad_osc_2026.md`.
