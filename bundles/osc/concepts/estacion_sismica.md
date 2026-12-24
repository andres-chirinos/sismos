---
type: Concept
title: "Estación Sísmica"
description: "Instalación instrumental de la red de vigilancia sísmica del Observatorio San Calixto (17 estaciones con registros diarios helicorder y prefijos FDSN propios)."
tags:
  - concepto
  - sismologia
  - estaciones
  - helicorders
  - osc-2026
  - "TLP:CLEAR"
sources:
  - id: osc-helis
    resource: "https://osc.org.bo/helis/"
    title: "Observatorio San Calixto — Red de Estaciones y Helicorders"
  - id: estaciones-csv
    resource: "/data/estaciones_sismicas.csv"
    title: "Catálogo de las 17 Estaciones Sísmicas del OSC"
  - id: helicorders-csv
    resource: "/data/registros_helicorders.csv"
    title: "Bitácora Diaria de Metadatos de Helicorders (sin GIFs binarios)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T19:00:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Estación sísmica"
      en: "Seismic station"
    alt_label:
      es:
        - "Estación sismológica"
        - "Red sísmica OSC"
      en:
        - "Seismological station"
  relations:
    - predicate: skos:related
      path: /concepts/sismometro.md
    - predicate: skos:related
      path: /concepts/acelerometro.md
    - predicate: skos:related
      path: /concepts/sismograma.md
    - predicate: skos:related
      path: /concepts/distancia_epicentral.md
    - predicate: skos:related
      path: /concepts/deteccion_sismica_preliminar.md
---

# Estación Sísmica

Una **estación sísmica** (o sismológica) es una instalación permanente equipada con sensores de movimiento del suelo —como un [Sismómetro](sismometro.md) o un [Acelerómetro](acelerometro.md)—, digitalizadores y sistemas de telemetría encargados de registrar continuamente las ondas generadas por un [Sismo](sismo.md) en forma de [Sismograma](sismograma.md).[^osc-helis]

## Red operativa del Observatorio San Calixto (17 estaciones)

El portal `/helis/` publica metadatos y registros diarios de exactamente **17 estaciones** (`AOEA`, `AOES`, `BBOB`, `BBOD`, `BBOE`, `BBOJ`, `BBOP`, `BBOR`, `BBOT`, `LPAZ`, `SIV`, `SOEA`, `SOEO`, `SOEP`, `SOET`, `SOEV` y `SOSC`), tabuladas en [data/estaciones_sismicas.csv](../data/estaciones_sismicas.csv) (y previstas en el descriptor `datasets/estaciones_sismicas.md`).[^osc-helis][^estaciones-csv]

- **Instrumentación:** `2` acelerómetros (`AOEA`, `AOES`), `12` sismómetros de corto período y `3` sismómetros de banda ancha (`SOEA`, `SOEO`, `SOET`).[^estaciones-csv]
- **Telemetría:** `11` estaciones con enlace por internet móvil, `4` por enlace de radiofrecuencia (`BBOB`, `BBOD`, `BBOE`, `BBOJ`) y `2` por enlace satelital vinculadas al Sistema Internacional de Monitoreo de CTBTO: `LPAZ` (primaria) y `SIV` (secundaria).[^estaciones-csv]

## Prefijos FDSN y ventana móvil de helicorders (8 días)

Cada estación publica imágenes GIF diarias de helicorders bajo el patrón FDSN `<EST>_<CHA>_<NET>_<LOC>.<YYYYMMDD>00.gif`, utilizando **seis combinaciones distintas** de canal, red y ubicación (`EHZ_BV_00`, `EHZ_BV_10`, `HHZ_BV_00`, `HNZ_BV_00`, `SHZ_BV_--` y `SHZ_GT_10`).[^estaciones-csv]

El portal conserva únicamente una **ventana móvil de 8 días** (desde `hoy - 7` hasta `hoy`, hora local de Bolivia `UTC-4`), por lo que el repositorio registra los metadatos diarios (URL, fecha, estado HTTP y tamaño en bytes) de manera acumulativa en [data/registros_helicorders.csv](../data/registros_helicorders.csv) sin almacenar los archivos GIF binarios en Git.[^helicorders-csv]

[^osc-helis]: Observatorio San Calixto (OSC), sección de estaciones sismológicas y helicorders diarios, https://osc.org.bo/helis/.
[^estaciones-csv]: Inventario tabular de las 17 estaciones sísmicas del OSC (`/data/estaciones_sismicas.csv`).
[^helicorders-csv]: Bitácora acumulativa de metadatos diarios de sismogramas helicorder (`/data/registros_helicorders.csv`).
