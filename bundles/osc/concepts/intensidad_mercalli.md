---
type: Concept
title: "Intensidad de Mercalli Modificada (MM)"
description: "Escala cualitativa de doce grados (I a XII) que evalúa los efectos percibidos por la población y el daño en construcciones, incorporada en el portal WordPress OSC 2026."
tags:
  - concepto
  - sismologia
  - intensidad
  - mercalli
  - osc-2026
  - "TLP:CLEAR"
sources:
  - id: osc-cultura
    resource: "https://osc.org.bo/cultura/#tab-i"
    title: "Observatorio San Calixto — Glosario Sísmico (Letra I)"
  - id: osc-portal
    resource: "https://osc.org.bo/sismicidad/"
    title: "Observatorio San Calixto — Portal WordPress de Sismicidad (2026)"
  - id: prelim-csv
    resource: "/data/sismology_preliminar.csv"
    title: "Detecciones Sísmicas Preliminares del OSC (auto_bul)"
  - id: ds-sismologia
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo del Observatorio San Calixto"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T19:00:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Intensidad de Mercalli Modificada"
      en: "Modified Mercalli intensity scale"
    alt_label:
      es:
        - "MM"
        - "Intensidad MM"
        - "Escala de Mercalli Modificada"
      en:
        - "MMI"
        - "Modified Mercalli"
  relations:
    - predicate: skos:related
      path: /concepts/sismo.md
    - predicate: skos:related
      path: /concepts/escala_richter.md
    - predicate: skos:related
      path: /concepts/intensidad_de_mercalli_modificada_mm.md
    - predicate: skos:related
      path: /concepts/intensidad.md
    - predicate: skos:related
      path: /concepts/isosista.md
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
---

# Intensidad de Mercalli Modificada (MM)

La **Intensidad de Mercalli Modificada (`MM`)** es una escala cualitativa de doce grados (`I` a `XII`) que describe la severidad de la sacudida sísmica en un lugar específico a partir de la percepción humana, el movimiento de objetos y los daños observados en estructuras.[^osc-cultura]

## Diferencia respecto a la magnitud

A diferencia de la [Escala de Richter](escala_richter.md) (y otras escalas de magnitud instrumental), que asigna un valor único por [Sismo](sismo.md) en función de la energía elástica liberada en la fuente, la intensidad `MM` varía según la distancia al epicentro, la [Profundidad Focal](profundidad_focal.md) y las condiciones locales del suelo. Sus contornos de igual intensidad se representan mediante [Isosistas](isosista.md).[^osc-cultura]

## Incorporación en el portal WordPress OSC 2026

El portal WordPress del Observatorio San Calixto incorporó el campo `Intensidad (MM)` (`intensidad_mm`) tanto en las fichas de eventos validados (`/detalle-sismo/?ID=<N>`, catálogo [Sismología de Bolivia](../datasets/sismologia_bolivia.md)) como en las detecciones automáticas preliminares (`/detalle-auto/?ID=<N>`, [data/sismology_preliminar.csv](../data/sismology_preliminar.csv)).[^osc-portal][^ds-sismologia][^prelim-csv]

- En eventos validados se observan valores en numeración romana y variantes de capitalización históricas (por ejemplo `I M.M.`, `I-Ii M.M.`), así como `No procesada` cuando el reporte aún no tiene evaluación macrosísmica.
- En el conjunto preliminar [data/sismology_preliminar.csv](../data/sismology_preliminar.csv) (`44` registros), `40` eventos figuran como `No procesada` y `4` como `No calculada`.[^prelim-csv]

Para las entradas textuales del glosario institucional del OSC, consulte [Intensidad de Mercalli Modificada (MM) — glosario](intensidad_de_mercalli_modificada_mm.md) e [Intensidad](intensidad.md).

[^osc-cultura]: Observatorio San Calixto (OSC), glosario sísmico institucional (letra I), https://osc.org.bo/cultura/#tab-i.
[^osc-portal]: Observatorio San Calixto (OSC), portal WordPress y páginas de detalle de eventos sísmicos, https://osc.org.bo/sismicidad/.
[^prelim-csv]: Registro tabular de detecciones automáticas preliminares (`/data/sismology_preliminar.csv`).
[^ds-sismologia]: Dataset principal de sismología de Bolivia (`/datasets/sismologia_bolivia.md`).
