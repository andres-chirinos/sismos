---
type: Variable
title: "Magnitud (`magnitud`)"
description: "Definición semántica Contract-First del campo magnitud en los catálogos sísmicos del Observatorio San Calixto."
resource: "/data/datapackage.yaml#sismology/magnitud"
tags:
  - variable
  - sismologia
  - magnitud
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
      path: /concepts/escala_richter.md
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
---

# Magnitud (`magnitud`)

Cuantifica el tamaño estimado de cada evento registrado en [Sismología de Bolivia](../datasets/sismologia_bolivia.md) sobre una escala logarítmica de magnitud sísmica asociada operativamente a la [Escala de Richter](../concepts/escala_richter.md).[^contrato-dp] En el catálogo activo `sismology` existen `0` valores nulos (`136` calificadores textuales no numéricos preservados en `observaciones`).

La definición física de tipo y cotas válidas reside exclusivamente en [sismology.schema.json](../data/sismology.schema.json).[^contrato-dp]

## Advertencias Semánticas y Longitudinales

- **Mezcla implícita de escalas:** El catálogo del Observatorio San Calixto no publica una columna separada para el tipo de escala; aunque se refiere habitualmente como magnitud local (`ML`), los boletines operativos pueden emplear `ML`, magnitud de ondas de cuerpo (`Mb`) o magnitud de momento (`Mw`) en telesismos relevantes, detalle que ocasionalmente aparece anotado en `observaciones`.
- **Carácter logarítmico:** Un incremento de una unidad implica diez veces mayor amplitud de onda y aproximadamente `31.6` veces más energía liberada; los promedios aritméticos resumen la distribución del catálogo, no promedios lineales de energía.
- **Telesismos y duplicados:** Para máximos o promedios nacionales estrictos, combine la deduplicación física y el filtro espacial descritos en [Regímenes Históricos y Advertencias de Calidad del Catálogo OSC](../rules/regimenes_historicos_osc.md) y [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md).[^regimenes-osc]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico de `sismology`.
[^regimenes-osc]: Diagnóstico de calidad y regímenes históricos en `/rules/regimenes_historicos_osc.md`.
