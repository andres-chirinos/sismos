---
okf_version: "0.3"
title: "Sismología Consolidada Multiagencia — Cuadrante de Bolivia"
description: "Bundle maestro ODKN v0.4 que consolida, triangula y deduplica eventos sísmicos en el cuadrante [-75.0, -28.0, -52.0, -5.0] a partir de 8 bundles fuente (OSC, USGS, EMSC, GFZ, USP-BR, ISC, Global CMT y CSN Chile) con atribución explícita por evento."
license: "CC-BY-4.0"
x-odkn:
  base_uri: https://github.com/andres-chirinos/sismos/bundles/consolidado/
  tlp_ceiling: "TLP:CLEAR"
  prefixes:
    dct: http://purl.org/dc/terms/
    dcat: http://www.w3.org/ns/dcat#
    skos: http://www.w3.org/2004/02/skos/core#
    wikidata: https://www.wikidata.org/wiki/
  type_map:
    Classification: data
    Crosswalk: data
---

# Sismología Consolidada Multiagencia — Cuadrante de Bolivia

Catálogo maestro consolidado de **`56,777` eventos sísmicos físicos únicos** (de `112,144` registros fuente en `8` agencias, con `27,770` eventos triangulados por `>= 2` fuentes, `25,162` dentro del bounding box nacional de Bolivia y `995` enriquecidos con tensor de momento `Mw` de Global CMT).

## Datasets

* [Catálogo Sísmico Consolidado Multiagencia](datasets/sismos_consolidado.md) - Tabla maestra deduplicada (`56,777` eventos físicos, consenso, dispersión epistémica y atribución).
* [Tabla Puente de Enlace y Atribución por Fuente](datasets/sismos_fuentes_enlace.md) - Trazabilidad 1:N (`112,144` registros) entre cada evento consolidado y cada agencia contribuyente.

## Clasificaciones

* [Agencias Sísmicas y Atribución Institucional](classifications/agencias_atribucion.md) - Catálogo controlado de los `8` bundles fuente con licencia SPDX, plantilla de enlace oficial y texto de atribución obligatorio.

## Variables

* [Índice de Variables y Schema Index](variables/index.md) - Definiciones semánticas Contract-First DRY.

## Computaciones

* [Resumen de Triangulación y Cobertura Multiagencia](computations/resumen_triangulacion_consolidada.md) - Consulta DuckDB reproducible de métricas de concordancia, dispersión y aporte por agencia.

## Reglas

* [Metodología de Consolidación, Deduplicación y Atribución Multiagencia](rules/metodologia_consolidacion_y_atribucion.md) - Tolerancias espacio-temporales, jerarquía científica y preservación de licencias.

## Registro de Curación

* [Registro de Curación](log.md) - Bitácora cronológica de consolidación.
