---
okf_version: "0.3"
title: "Sismología Cuadrante Bolivia — Centro de Sismologia da USP / RSBR (Brasil)"
description: "Catálogo sísmico regional abierto del Centro de Sismologia da Universidade de São Paulo (IAG-USP / RSBR FDSNWS) en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0]."
license: "CC-BY-4.0"
x-odkn:
  base_uri: https://github.com/andres-chirinos/sismos/bundles/usp_br/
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

# Sismología Cuadrante Bolivia — Centro de Sismologia da USP / RSBR (Brasil)

Bundle ODKN v0.4 autónomo de eventos sísmicos extraídos de **Centro de Sismologia da Universidade de São Paulo (IAG-USP) / RSBR** dentro del cuadrante extendido de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`), listo para federación y triangulación multiagencia.

## Datasets

* [Sismología Cuadrante Bolivia — Centro de Sismologia da USP / RSBR (Brasil)](datasets/eventos_sismicos.md) - Catálogo normalizado FDSN (`6,807` eventos, `2009-06-15` a `2026-12-18`) en CSV y Parquet.

## Variables

* [Índice de Variables y Schema Index](variables/index.md) - Definiciones semánticas Contract-First DRY enlazadas al contrato físico.

## Reglas

* [Fuente, Licencia y Reglas de Atribución](rules/fuente_y_atribucion.md) - Licenciamiento abierto, cobertura espacial, umbrales y atribución institucional obligatoria.

## Registro de Curación

* [Registro de Curación](log.md) - Bitácora cronológica del bundle.
