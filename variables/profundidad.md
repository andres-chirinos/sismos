---
type: Variable
title: "Profundidad (`profundidad`)"
description: "Definición semántica Contract-First del campo profundidad en el catálogo sísmico del Observatorio San Calixto y tratamiento de nulos históricos."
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
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
x-odkn:
  relations:
    - predicate: skos:closeMatch
      path: /classifications/profundidad_focal_categorias.md
    - predicate: skos:related
      path: /concepts/profundidad_focal.md
---

# Profundidad (`profundidad`)

Expresa la distancia vertical en kilómetros desde la superficie terrestre hasta el hipocentro de cada evento en [Sismología de Bolivia](../datasets/sismologia_bolivia.md), correspondiendo al concepto de dominio [Profundidad Focal](../concepts/profundidad_focal.md).[^contrato-dp]

Las propiedades físicas de almacenamiento, nulabilidad y rango residen exclusivamente en [sismology.schema.json](../data/sismology.schema.json).[^contrato-dp] Para la estratificación discreta (`superficial`, `intermedio`, `profundo`), consulte [Categorías de Profundidad Focal](../classifications/profundidad_focal_categorias.md).

## Advertencias Semánticas y Longitudinales

- **Era cualitativa `2009–2015`:** Existen `309` registros históricos sin valor numérico en esta columna porque los boletines originales del OSC reportaban categorías textuales (`Superficial km`, `Intermedio km`, `Profundo km`), preservadas por el extractor en `observaciones` con el sufijo `| Profundidad: ...`.[^regimenes-osc]
- **Prohibición de imputación silenciosa:** Conforme a [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md), los valores nulos **nunca** deben convertirse a `0` ni asignarse como `superficial`; deben conservarse explícitamente bajo el código `sin_dato_numerico`.[^regimenes-osc]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico de `sismology`.
[^regimenes-osc]: Diagnóstico de la era de profundidad cualitativa en `/rules/regimenes_historicos_osc.md`.
