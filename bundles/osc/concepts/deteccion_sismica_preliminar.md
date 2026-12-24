---
type: Concept
title: "Detección Sísmica Preliminar (auto_bul)"
description: "Registro automático no revisado de eventos sísmicos publicado por el Observatorio San Calixto bajo la etiqueta PRELIMINAR en /detalle-auto/?ID=<N>."
tags:
  - concepto
  - sismologia
  - preliminar
  - auto-bul
  - osc-2026
  - "TLP:CLEAR"
sources:
  - id: osc-auto
    resource: "https://osc.org.bo/detalle-auto/?ID=1"
    title: "Observatorio San Calixto — Detección Automática Preliminar (tabla auto_bul)"
  - id: prelim-csv
    resource: "/data/sismology_preliminar.csv"
    title: "Detecciones Sísmicas Preliminares del OSC (data/sismology_preliminar.csv)"
  - id: ds-sismologia
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Validado del Observatorio San Calixto"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T19:00:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Detección sísmica preliminar"
      en: "Preliminary automatic seismic detection"
    alt_label:
      es:
        - "auto_bul"
        - "Evento preliminar"
        - "Boletín automático"
      en:
        - "Automatic bulletin"
  relations:
    - predicate: skos:related
      path: /concepts/sismo.md
    - predicate: skos:related
      path: /concepts/estacion_sismica.md
    - predicate: skos:related
      path: /concepts/intensidad_mercalli.md
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
---

# Detección Sísmica Preliminar (`auto_bul`)

Una **detección sísmica preliminar** es un registro generado automáticamente a partir de las señales de la red instrumental del Observatorio San Calixto (OSC) antes de la revisión y validación manual por analistas sismólogos. En el portal WordPress OSC 2026 estos registros se publican en `/detalle-auto/?ID=<N>` (tabla fuente `auto_bul`), identificados con la insignia `PRELIMINAR`.[^osc-auto]

## Características operativas y advertencia de uso

Todos los registros de [data/sismology_preliminar.csv](../data/sismology_preliminar.csv) incluyen la advertencia textual de la fuente indicando que sus parámetros son preliminares y pueden actualizarse tras el análisis humano.[^prelim-csv]

- **Cobertura inicial observada:** `44` registros acumulados (`id_preliminar` `1` a `49`, con brechas en los identificadores `18, 19, 20, 21, 48`), entre el `2026-08-20 15:05:13` y el `2026-12-23 05:11:11` hora local (`2026-08-20 19:05:13` a `2026-12-23 09:11:11` UTC).[^prelim-csv]
- **Intensidad macrosísmica:** `40` registros marcan `No procesada` y `4` marcan `No calculada` en `intensidad_mm` (véase [Intensidad de Mercalli Modificada (MM)](intensidad_mercalli.md)).[^prelim-csv]
- **Política de conservación (*append-only*):** En el repositorio (`data/sismology_preliminar.csv` y el futuro descriptor `datasets/sismologia_preliminar.md`), las detecciones preliminares nunca se borran cuando son retiradas o reemplazadas en el portal, permitiendo auditar la precisión del sistema automático frente al catálogo validado [Sismología de Bolivia](../datasets/sismologia_bolivia.md).[^ds-sismologia]

## Diferencias frente a eventos validados

La revisión humana puede ajustar tiempo origen, coordenadas, magnitud y profundidad respecto a la solución `auto_bul`. Por ejemplo, la detección preliminar `ID=49` (`M 4.4`, `2026-12-23 05:11:11` hrs, `-20.39, -68.73`, `111 km`) corresponde al evento validado `ID=5605` (`M 4.6`, `05:11:12` hrs, `-20.37, -68.73`, `109.6 km`), mientras que `ID=47` (`M 3.7`, `2026-12-21 21:04:55` hrs) corresponde a `ID=5602` (`M 3.6`, `21:04:57` hrs). Por ello, los reportes preliminares **no** deben mezclarse con conteos oficiales de [Sismo](sismo.md) sin una ventana explícita de cruce espacio-temporal.

[^osc-auto]: Observatorio San Calixto (OSC), endpoint `/detalle-auto/?ID=<N>` respaldado por la tabla `auto_bul`, https://osc.org.bo/detalle-auto/?ID=1.
[^prelim-csv]: Registro acumulativo de detecciones sísmicas preliminares (`/data/sismology_preliminar.csv`).
[^ds-sismologia]: Catálogo validado de eventos sísmicos de Bolivia (`/datasets/sismologia_bolivia.md`).
