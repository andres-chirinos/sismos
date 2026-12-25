---
type: Rule
title: "Regímenes Históricos y Advertencias de Calidad del Catálogo OSC"
description: "Regla documental que sistematiza los siete regímenes históricos y anomalías empíricas del catálogo sísmico del Observatorio San Calixto (2009–2026), incluyendo el rediseño WordPress de diciembre de 2026."
tags:
  - rule
  - calidad
  - regimenes-historicos
  - sismologia
  - "TLP:CLEAR"
sources:
  - id: src-historica
    resource: "/datasets/sismologia_bolivia_historica.md"
    title: "Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)"
  - id: src-activa
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)"
  - id: src-migracion
    resource: "/rules/migracion_portal_wordpress_2026.md"
    title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
  - id: osc-portal
    resource: "https://osc.org.bo/"
    title: "Observatorio San Calixto (OSC)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismologia_bolivia_historica.md
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /rules/deduplicacion_y_filtro_espacial.md
    - predicate: skos:related
      path: /rules/migracion_portal_wordpress_2026.md
    - predicate: skos:related
      path: /rules/cambio_umbrales_profundidad_osc_2026.md
---

# Regímenes Históricos y Advertencias de Calidad del Catálogo OSC

La línea base histórica congelada en [Sismología de Bolivia — Catálogo Histórico Congelado](../datasets/sismologia_bolivia_historica.md) (`data/sismology_historica.csv`, **`4,777`** filas entre `2009-04-18` y **`2026-12-21`**, `ID=1..5602`) proviene de los boletines del antiguo portal Joomla del Observatorio San Calixto (OSC).[^src-historica][^osc-portal] Desde diciembre de 2026 convive con el [Catálogo Activo WordPress](../datasets/sismologia_bolivia.md) (`4,812` filas, `ID=1..5605`).[^src-activa] Antes de realizar series temporales, agregaciones nacionales o comparaciones entre años, deben considerarse estos **siete regímenes históricos** verificados empíricamente.

## 1. Era de profundidad cualitativa (2009–2015)

En `sismology_historica` existen exactamente **309 filas** (`6.47%` del catálogo histórico) con valor nulo en [Profundidad](../variables/profundidad.md), concentradas en el período `2009–2015` (excepto `2012`, que tiene `36` filas numéricas y `15` nulas).[^src-historica] En `sismology` activo la cifra es **312 filas** nulas (`342` calificadores textuales preservados en `observaciones`). Durante esa etapa, el OSC publicaba categorías textuales (`Superficial km`, `Intermedio km`, `Intermedia km`, `Profundo km`) en lugar de kilómetros numéricos.[^osc-portal] El extractor preserva el texto cualitativo en `observaciones` con el sufijo `| Profundidad: ...`, de modo que no debe imputarse como `0` ni descartarse.

## 2. Salto de volumen de registro desde 2016

Entre `2009` y `2015` el catálogo histórico contiene entre **28 y 59 eventos por año**; entre `2016` y `2025` el volumen asciende a **322–463 eventos por año**, alcanzando **473 eventos en `2026`** (hasta `2026-12-21` en `sismology_historica`).[^src-historica] Este quiebre refleja la ampliación de la cobertura instrumental y la sistematización digital en el portal del OSC, y **no** un aumento geofísico abrupto de la sismicidad boliviana.[^osc-portal] Los conteos previos a `2016` no son directamente comparables con la serie `2016–2026`.

## 3. Introducción progresiva de la columna `referencias` (2022–2026)

La columna `referencias` (cita bibliográfica formal del boletín diario, preservada únicamente en `sismology_historica`) está casi vacía entre `2009` y `2021` (solo `1` registro en `2016` y `1` en `2017`), atraviesa una transición parcial en `2022` (`47` de `412` filas, `11.4%`) y alcanza el **100% de completitud entre `2023` y `2026`**: **`1,781`** filas pobladas en total frente a `2,996` nulos históricos.[^src-historica]

## 4. Corrupción histórica de acentos y variaciones de prefijo en `region_base`

En la línea base Joomla (`2009–2025`), el portal omitía tildes y `ñ` truncando palabras (`Potos`, `Per`, `Japn`, `uflo de Chavez`).[^src-historica] En diciembre de 2026 los últimos boletines Joomla omitieron además el prefijo `Prov.` (por ejemplo `Daniel Campos, Potosí` frente a `Prov. Daniel Campos, Potosí`). El nuevo portal WordPress reparó retroactivamente la codificación y restauró prefijos en `3,386` filas superpuestas; aun así, cualquier agregación subnacional debe normalizar acentos y prefijos antes de mapear contra [Departamentos de Bolivia](../classifications/departamentos_bolivia.md).[^src-migracion]

## 5. Telesismos y eventos fronterizos fuera de Bolivia

Aunque el catálogo histórico está centrado en Bolivia (**`4,702` filas**, **`98.43%`**, excluyendo topónimos extranjeros y fronterizos), también incluye **75 registros** con referencias extranjeras o binacionales (**`66` exclusivamente del exterior** —Chile, Perú, Argentina, Brasil, Japón, México, Haití y Ecuador— y **`9` fronterizos con Bolivia**). Desde el punto de vista geométrico, **48 filas** caen fuera del bounding box de Bolivia `[-69.64, -22.90, -57.45, -9.67]` (tanto en `sismology_historica` como en `sismology` activo).[^src-historica] Para estadísticas estrictamente nacionales aplique [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](deduplicacion_y_filtro_espacial.md).

## 6. Registros duplicados con distinto `ID=` y responsables nulos

Si bien [Enlace de Detalle](../variables/enlace_detalle.md) es único en las **`4,777`** filas de `sismology_historica`, el portal republicó en ocasiones el mismo evento físico bajo distintos parámetros `ID=`: existen **18 grupos exactos (`37` filas)** que comparten idéntica tupla `(fecha_hora_registro, latitud, longitud, magnitud)` (`19` filas redundantes -> **`4,758`** eventos físicos únicos en `sismology_historica`, **`4,793`** en `sismology` activo y **`4,795`** en su unión).[^src-historica] Adicionalmente, existen **5 filas históricas** con `responsable` nulo (`4,772` pobladas).

## 7. Rediseño del portal WordPress OSC (diciembre de 2026)

En diciembre de 2026 el OSC sustituyó su plataforma Joomla por WordPress (`https://osc.org.bo/`), introduciendo simultáneamente un cambio de esquema, una nueva leyenda de profundidad focal (`0–75 / 75–350 / > 350 km`), la tabla de detecciones preliminares `auto_bul`, el catálogo de `17` estaciones y helicorders, la documentación unificada y el glosario `/cultura/`.[^src-migracion] Simultáneamente retiró `responsable` y `referencias`, eliminó `2` eventos (`ID=5537`, `ID=5539`), agregó `37` registros (`36` huecos históricos más `ID=5605`), incorporó `intensidad_mm` (con normalización `ucwords`) y `fecha_hora_utc`, y publicó `21` de `29` eventos de `2026-12` (`ID>=5583`) con `2` decimales de coordenadas. El detalle íntegro de esta transición figura en [Migración del Portal Joomla a WordPress OSC (diciembre de 2026)](migracion_portal_wordpress_2026.md) y [Cambio de Umbrales de Profundidad Focal del Portal OSC 2026](cambio_umbrales_profundidad_osc_2026.md).

[^src-historica]: Línea base congelada `data/sismology_historica.csv` en `/datasets/sismologia_bolivia_historica.md`.
[^src-activa]: Catálogo activo `data/sismology.csv` en `/datasets/sismologia_bolivia.md`.
[^src-migracion]: Detalle de la migración Joomla a WordPress en `/rules/migracion_portal_wordpress_2026.md`.
[^osc-portal]: Observatorio San Calixto (OSC), portal oficial de sismología, https://osc.org.bo/.
