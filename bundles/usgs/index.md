---
okf_version: "0.3"
title: "Sismología Cuadrante Bolivia — USGS ComCat (EE.UU.)"
description: "Catálogo sísmico abierto del U.S. Geological Survey (USGS ComCat FDSNWS) en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0] desde 2009."
license: "CC0-1.0"
x-odkn:
  base_uri: https://github.com/andres-chirinos/sismos/bundles/usgs/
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

# Sismología Cuadrante Bolivia — USGS ComCat (EE.UU.)

Bundle ODKN v0.4 autónomo de eventos sísmicos extraídos de **U.S. Geological Survey (USGS) — Earthquake Hazards Program** dentro del cuadrante extendido de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`), listo para federación y triangulación multiagencia.

## Datasets

* [Sismología Cuadrante Bolivia — USGS ComCat (EE.UU.)](datasets/eventos_sismicos.md) - Catálogo normalizado FDSN (`11,203` eventos, `2009-01-01` a `2026-12-24`) en CSV y Parquet.

## Variables

* [Índice de Variables y Schema Index](variables/index.md) - Definiciones semánticas Contract-First DRY enlazadas al contrato físico.

## Reglas

* [Fuente, Licencia y Reglas de Atribución](rules/fuente_y_atribucion.md) - Licenciamiento abierto, cobertura espacial, umbrales y atribución institucional obligatoria.

## Registro de Curación

* [Registro de Curación](log.md) - Bitácora cronológica del bundle.
