---
type: Concept
title: "Profundidad Focal"
description: "Distancia vertical en kilómetros desde la superficie terrestre hasta el hipocentro donde se origina la ruptura sísmica."
tags:
  - concepto
  - sismologia
  - profundidad
  - skos
  - "TLP:CLEAR"
sources:
  - id: wikidata-q1054718
    resource: "https://www.wikidata.org/wiki/Q1054718"
    title: "Wikidata: Depth of focus (Q1054718)"
  - id: usgs-focal-depth
    resource: "https://earthquake.usgs.gov/learn/glossary/?term=focal%20depth"
    title: "USGS Earthquake Glossary: Focal depth"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Profundidad focal"
      en: "Depth of focus (hypocenter)"
    alt_label:
      es:
        - "Profundidad hipocentral"
        - "Profundidad del foco sísmico"
      en:
        - "Focal depth"
        - "Hypocenter depth"
  relations:
    - predicate: skos:exactMatch
      ref: wikidata:Q1054718
    - predicate: skos:related
      path: /concepts/sismo.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_categorias.md
    - predicate: skos:related
      path: /variables/profundidad.md
---

# Profundidad Focal

La **profundidad focal** (o profundidad hipocentral) es la distancia vertical, expresada en kilómetros, entre la superficie terrestre y el hipocentro o foco donde se inicia la ruptura de un [Sismo](sismo.md).[^wikidata-q1054718][^usgs-focal-depth]

## Relevancia tectónica en Bolivia

La profundidad focal constituye un parámetro determinante para interpretar el origen geodinámico y el peligro sísmico en Bolivia:[^usgs-focal-depth]

- **Sismos superficiales (`< 70 km`)**: ocurren en la corteza continental andina y en sistemas de fallas locales (como el Chapare, Cochabamba, Santa Cruz y el oeste andino). Debido a la corta distancia al terreno habitado, presentan el mayor potencial de ser sentidos intensamente y causar daños en superficie incluso a magnitudes moderadas.[^usgs-focal-depth]
- **Sismos intermedios (`70 km` a `< 300 km`)**: se generan en la placa de Nazca en subducción por debajo del Altiplano (con fuerte concentración en Potosí y Oruro). Representan la fracción mayoritaria del catálogo boliviano y, al disipar parte de su energía durante el trayecto hacia la superficie, suelen producir menor daño local que un evento superficial equivalente.[^usgs-focal-depth]
- **Sismos profundos (`>= 300 km`)**: se originan en la zona de Wadati-Benioff profunda, alcanzando hasta ~`700 km` bajo el norte de La Paz, Santa Cruz y Chuquisaca. Aunque pueden registrar magnitudes elevadas, raramente causan daños severos en el área epicentral debido a la gran atenuación geométrica.[^usgs-focal-depth]

## Representación en el bundle

En este paquete de conocimiento, la medición numérica se documenta en la variable [Profundidad](../variables/profundidad.md) y su estratificación discreta se formaliza en la clasificación [Categorías de Profundidad Focal](../classifications/profundidad_focal_categorias.md). Para el tratamiento analítico de los registros históricos sin profundidad numérica (`2009–2015`), consulte [Regímenes Históricos y Advertencias de Calidad del Catálogo OSC](../rules/regimenes_historicos_osc.md).

[^wikidata-q1054718]: Wikidata — Depth of focus (`Q1054718`), https://www.wikidata.org/wiki/Q1054718.
[^usgs-focal-depth]: U.S. Geological Survey (USGS) Earthquake Glossary — Focal depth, https://earthquake.usgs.gov/learn/glossary/?term=focal%20depth.
