---
type: Rule
title: "Metodología de Consolidación, Deduplicación y Atribución Multiagencia"
description: "Regla determinística que define el clustering espacio-temporal, la prevención de colapso de réplicas, la jerarquía científica de soluciones preferidas y la preservación íntegra de atribuciones y licencias."
tags:
  - rule
  - consolidacion
  - deduplicacion
  - atribucion
  - "TLP:CLEAR"
sources:
  - id: dp-cons
    resource: "/data/datapackage.yaml"
    title: "Data Package del Catálogo Sísmico Consolidado"
  - id: repo-bundles
    resource: "https://github.com/andres-chirinos/sismos/blob/main/bundles.yaml"
    title: "Registro Maestro de Bundles ODKN (bundles.yaml)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:42:32Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismos_consolidado.md
    - predicate: skos:related
      path: /datasets/sismos_fuentes_enlace.md
---

# Metodología de Consolidación, Deduplicación y Atribución Multiagencia

La consolidación ejecutada por `pipelines/consolidate.py` agrupa las soluciones publicadas por los `8` bundles independientes del catálogo (`bundles/osc`, `bundles/usgs`, `bundles/emsc`, `bundles/gfz`, `bundles/usp_br`, `bundles/isc`, `bundles/gcmt` y `bundles/csn_cl`) dentro del cuadrante `[-75.0, -28.0, -52.0, -5.0]` desde `2009-01-01`.[^repo-bundles][^dp-cons]

## 1. Reglas de Asociación y Deduplicación (Union-Find con Guarda de Diámetro)

- **Ventana temporal:** `|Δt_UTC| <= 30 s` por par, con guarda de diámetro máximo `<= 45 s` por clúster.
- **Distancia epicentral Haversine:** `<= 75.0 km`.
- **Tolerancia de profundidad:** `<= 50.0 km` cuando ambas soluciones tienen profundidad numérica (`<= 75.0 km` si alguna emplea profundidad fija estándar `10`, `12` o `33 km`).
- **Tolerancia de magnitud:** `<= 1.0` (`<= 1.3` cuando intervienen `gcmt` o `csn_cl` por diferencias de escala `Mw` vs `ML`).
- **No colapso de réplicas:** nunca se fusionan dos registros distintos de la misma agencia en un mismo clúster, salvo duplicados físicos exactos conocidos dentro de `osc` (`|Δt| <= 2 s`, `<= 10 km`, `|ΔM| <= 0.5`).

## 2. Jerarquía Científica de Solución Preferida y Consenso

- **Hipocentro preferido:** `isc` (relocalizado global) > `csn_cl` (relocalizado) > `osc` (red local Bolivia) > `usgs` > `gfz` > `emsc` > `usp_br` > `gcmt`.
- **Magnitud preferida:** `gcmt` (`Mw`) > `gfz` > `usgs` > `isc` > `osc` > `csn_cl` > `emsc` > `usp_br`.
- Adicionalmente se conservan los promedios aritméticos de consenso (`*_consenso`), las desviaciones estándar poblacionales (`std_*`) y la distancia máxima al consenso (`max_distancia_epicentral_km`).

## 3. Atribución Obligatoria y Trazabilidad de Licencias

- Ningún evento consolidado pierde su procedencia: cada fila de `sismos_consolidado` declara `fuentes_lista`, `subagencias_contribuyentes` (preservando aportes de `CSN`/`GUC`, `IGP`/`LIM`, `INPRES`/`SJA` dentro de EMSC/ISC), `licencias_involucradas` y `atribucion_fuentes`.
- La tabla puente `sismos_fuentes_enlace` preserva el 100 % de los registros originales (`evento_consolidado_id`, `agencia_codigo`, `evento_id_agencia`, `contribuyente_original`, `licencia_origen`), y se une en 3FN por `agencia_codigo` con [Agencias Sísmicas y Atribución Institucional](../classifications/agencias_atribucion.md) para reconstruir los enlaces oficiales y los textos completos de cita institucional sin duplicar cadenas repetitivas.

[^dp-cons]: Contratos de Plano 0 del catálogo consolidado en `/data/datapackage.yaml`.
[^repo-bundles]: Registro maestro de bundles en `bundles.yaml` del repositorio `andres-chirinos/sismos`.
