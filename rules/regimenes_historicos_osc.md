---
type: Rule
title: "Regímenes Históricos y Advertencias de Calidad del Catálogo OSC"
description: "Regla documental que sistematiza los seis regímenes históricos y anomalías empíricas del catálogo sísmico del Observatorio San Calixto (2009–2026)."
tags:
  - rule
  - calidad
  - regimenes-historicos
  - sismologia
  - "TLP:CLEAR"
sources:
  - id: src-dataset
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Histórico del Observatorio San Calixto"
  - id: osc-portal
    resource: "https://www.osc.org.bo"
    title: "Fundación Privada de Fieles Observatorio San Calixto (OSC)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /rules/deduplicacion_y_filtro_espacial.md
---

# Regímenes Históricos y Advertencias de Calidad del Catálogo OSC

El catálogo histórico publicado en [Sismología de Bolivia](../datasets/sismologia_bolivia.md) (`data/sismology.csv`, `4,764` filas entre `2009-04-18` y `2026-12-11`) proviene de la extracción continua de los boletines del Observatorio San Calixto (OSC).[^src-dataset][^osc-portal] Antes de realizar series temporales, agregaciones nacionales o comparaciones entre años, todo consumidor humano o agente debe considerar los seis regímenes históricos y advertencias de calidad verificados empíricamente sobre los datos.[^src-dataset]

## 1. Era de profundidad cualitativa (2009–2015)

Existen exactamente **309 filas** (`6.49%` del catálogo) con valor nulo en la columna [Profundidad](../variables/profundidad.md), todas concentradas en el período `2009–2015`.[^src-dataset] Durante esa etapa, el portal del OSC reportaba la profundidad focal como texto cualitativo (`Superficial km`, `Intermedio km`, `Profundo km`) en lugar de un número en kilómetros.[^osc-portal] El pipeline de extracción preserva el texto cualitativo original en la columna `observaciones` mediante el sufijo `| Profundidad: ...`, de modo que la información no se pierde pero no debe imputarse silenciosamente como `0` ni descartarse en conteos totales.[^src-dataset]

## 2. Salto de volumen de registro desde 2016

Entre `2009` y `2015` el catálogo contiene entre **28 y 59 eventos por año**, mientras que a partir de `2016` el volumen asciende abruptamente a **322–463 eventos por año**.[^src-dataset] Este quiebre refleja la ampliación de la cobertura instrumental y la sistematización de la publicación digital en el portal del OSC, y **no** un aumento geofísico abrupto de la sismicidad boliviana.[^osc-portal] En consecuencia, los conteos anuales previos a `2016` no son homogéneos ni directamente comparables con la serie `2016–2026`.

## 3. Introducción progresiva de la columna `referencias`

La columna `referencias` (cita bibliográfica formal del boletín diario del OSC) está prácticamente vacía entre `2009` y `2021`, atraviesa una transición parcial en `2022` (`47` de `412` filas pobladas, `11.4%`) y alcanza el **100% de completitud entre `2023` y `2026`** (`1,768` filas pobladas en total frente a `2,996` nulos históricos).[^src-dataset] La ausencia de `referencias` en años anteriores a `2023` es esperada y no indica un fallo de extracción.

## 4. Corrupción histórica de acentos y cambio de prefijo en `region_base`

Hasta finales de `2025`, el portal fuente del OSC omitía tildes y truncaba cadenas de texto alrededor de caracteres acentuados (por ejemplo `Potos`, `Per`, `Japn`, `poblaci`).[^src-dataset][^osc-portal] Entre finales de `2025` y `2026` la codificación fue normalizada (`Potosí`, `Lípez`), y desde **diciembre de 2026** los boletines recientes omiten además el prefijo `Prov.` en [Región Base](../variables/region_base.md) (por ejemplo `Daniel Campos, Potosí` en lugar de `Prov. Daniel Campos, Potosí`).[^src-dataset] Cualquier agrupación por provincia o departamento debe normalizar acentos, truncamientos y prefijos antes de mapear contra [Departamentos de Bolivia](../classifications/departamentos_bolivia.md).

## 5. Telesismos y eventos fronterizos fuera de Bolivia

Aunque el catálogo está centrado en Bolivia (`98.34%`, `4,685` filas), el OSC también publica eventos fronterizos y grandes telesismos de interés regional o global: contiene **79 registros** ubicados en países vecinos o del exterior (Chile, Perú, Argentina, Brasil, Japón, México, Haití y Ecuador) y **48 filas** cuyas coordenadas caen fuera del bounding box de Bolivia `[-69.64, -22.90, -57.45, -9.67]`.[^src-dataset] Las estadísticas estrictamente nacionales deben aplicar el filtro espacial normativo definido en [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](deduplicacion_y_filtro_espacial.md).

## 6. Registros duplicados con distinto `ID=` y responsables nulos

Si bien [Enlace de Detalle](../variables/enlace_detalle.md) es único en las `4,764` filas, el portal fuente republicó en ocasiones el mismo evento sísmico bajo distintos parámetros `ID=`: existen **18 grupos exactos (`37` filas)** que comparten idéntica tupla `(fecha_hora_registro, latitud, longitud, magnitud)` con distinto `enlace_detalle` (equivalente a `19` filas redundantes).[^src-dataset] Adicionalmente, existen **5 filas históricas** con `responsable` nulo.[^src-dataset] Para todo conteo de eventos físicos se debe aplicar la regla de deduplicación definida en [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](deduplicacion_y_filtro_espacial.md).

[^src-dataset]: Catálogo histórico `data/sismology.csv` y documentación en `/datasets/sismologia_bolivia.md`.
[^osc-portal]: Observatorio San Calixto (OSC), portal institucional y archivo de boletines sísmicos, https://www.osc.org.bo.
