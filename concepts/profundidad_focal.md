---
type: Concept
title: "Profundidad Focal"
description: "Distancia vertical en kilómetros desde la superficie terrestre hasta el hipocentro donde se origina la ruptura sísmica, integrando la definición del glosario OSC y ambos esquemas de umbrales (estándar y OSC 2026)."
tags:
  - concepto
  - sismologia
  - profundidad
  - glosario-osc
  - letra-p
  - skos
  - "TLP:CLEAR"
sources:
  - id: wikidata-q1054718
    resource: "https://www.wikidata.org/wiki/Q1054718"
    title: "Wikidata: Depth of focus (Q1054718)"
  - id: usgs-focal-depth
    resource: "https://earthquake.usgs.gov/learn/glossary/?term=focal%20depth"
    title: "USGS Earthquake Glossary: Focal depth"
  - id: osc-cultura
    resource: "https://osc.org.bo/cultura/#tab-p"
    title: "Observatorio San Calixto — Glosario Sísmico (Letra P)"
  - id: glosario-csv
    resource: "/data/glosario_sismico.csv"
    title: "Glosario Sísmico del Observatorio San Calixto (datos tabulares)"
  - id: osc-sismicidad
    resource: "https://osc.org.bo/sismicidad/"
    title: "Observatorio San Calixto — Mapa de Sismicidad (WordPress 2026)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T19:00:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Profundidad Focal"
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
      path: /concepts/hipocentro_o_foco.md
    - predicate: skos:related
      path: /concepts/zona_de_benioff.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_categorias.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_osc_2026.md
    - predicate: skos:related
      path: /crosswalks/profundidad_70_300_a_osc_75_350.md
    - predicate: skos:related
      path: /variables/profundidad.md
---

# Profundidad Focal

La **profundidad focal** (o profundidad hipocentral) es la distancia vertical, expresada en kilómetros, entre la superficie terrestre y el [Hipocentro o Foco](hipocentro_o_foco.md) donde se inicia la ruptura de un [Sismo](sismo.md).[^wikidata-q1054718][^usgs-focal-depth]

## Definición del Glosario OSC

> Profundidad del foco por debajo de la superficie de la Tierra.

Entrada integrada del glosario institucional del Observatorio San Calixto (letra `P`, `/cultura/#tab-p` y [data/glosario_sismico.csv](../data/glosario_sismico.csv)).[^osc-cultura][^glosario-csv]

## Relevancia tectónica y doble esquema de umbrales en Bolivia

En este paquete conviven **dos clasificaciones** de profundidad focal para preservar la comparabilidad histórica junto con los nuevos umbrales visuales del portal WordPress OSC 2026:[^usgs-focal-depth][^osc-sismicidad]

| Categoría | Estándar histórico (`profundidad_focal_categorias`) | Portal WordPress OSC 2026 (`profundidad_focal_osc_2026`) | Relevancia geodinámica en Bolivia |
| :--- | :--- | :--- | :--- |
| Superficial | `< 70 km` | `0 - 75 km` (JS: `<= 75 km`) | Corteza continental andina y fallas locales (Chapare, Cochabamba, Santa Cruz y oeste andino); mayor potencial de daño en superficie incluso a magnitudes moderadas.[^usgs-focal-depth] |
| Intermedio | `70 km` a `< 300 km` | `75 - 350 km` (JS: `75 < prof <= 350 km`) | Subducción de la placa de Nazca bajo el Altiplano (Potosí y Oruro); fracción mayoritaria del catálogo boliviano.[^usgs-focal-depth] |
| Profundo | `>= 300 km` | `> 350 km` (JS: `> 350 km`) | [Zona de Benioff](zona_de_benioff.md) profunda (~hasta `700 km` bajo el norte de La Paz, Santa Cruz y Chuquisaca); menor daño local por atenuación geométrica.[^usgs-focal-depth] |

## Representación en el bundle

La medición numérica se documenta en la variable [Profundidad](../variables/profundidad.md). Las dos estratificaciones discretas se formalizan en [Categorías de Profundidad Focal](../classifications/profundidad_focal_categorias.md) (estándar) y [Categorías de Profundidad Focal — OSC 2026](../classifications/profundidad_focal_osc_2026.md) (leyenda de `/sismicidad/`).[^osc-sismicidad] La correspondencia geométrica de referencia y la advertencia de reclasificar directamente con el valor numérico constan en [Crosswalk de Profundidad Focal: 70/300 km a OSC 75/350 km](../crosswalks/profundidad_70_300_a_osc_75_350.md) y en [Cambio de Umbrales de Profundidad Focal del Portal OSC 2026](../rules/cambio_umbrales_profundidad_osc_2026.md).

Para el tratamiento analítico de los registros históricos sin profundidad numérica (`2009–2015`), consulte [Regímenes Históricos y Advertencias de Calidad del Catálogo OSC](../rules/regimenes_historicos_osc.md).

[^wikidata-q1054718]: Wikidata — Depth of focus (`Q1054718`), https://www.wikidata.org/wiki/Q1054718.
[^usgs-focal-depth]: U.S. Geological Survey (USGS) Earthquake Glossary — Focal depth, https://earthquake.usgs.gov/learn/glossary/?term=focal%20depth.
[^osc-cultura]: Observatorio San Calixto (OSC), glosario sísmico institucional (letra P), https://osc.org.bo/cultura/#tab-p.
[^glosario-csv]: Glosario sísmico tabular del OSC (`/data/glosario_sismico.csv`).
[^osc-sismicidad]: Observatorio San Calixto (OSC), mapa interactivo `/sismicidad/` y leyenda `getColorProfundidad(prof)`, https://osc.org.bo/sismicidad/.
