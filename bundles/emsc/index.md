---
okf_version: "0.3"
title: "Sismología Cuadrante Bolivia — EMSC / CSEM SeismicPortal (Europa)"
description: "Catálogo sísmico abierto del European-Mediterranean Seismological Centre (EMSC/CSEM FDSNWS, CC-BY-4.0) en el cuadrante extendido de Bolivia [-75.0, -28.0, -52.0, -5.0] para M >= 3.0."
license: "CC-BY-4.0"
x-odkn:
  base_uri: https://github.com/andres-chirinos/sismos/bundles/emsc/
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

# Sismología Cuadrante Bolivia — EMSC / CSEM SeismicPortal (Europa)

Bundle ODKN v0.4 autónomo de eventos sísmicos extraídos de **European-Mediterranean Seismological Centre (EMSC / CSEM)** dentro del cuadrante extendido de Bolivia (`[-75.0, -28.0, -52.0, -5.0]`), listo para federación y triangulación multiagencia.

## Datasets

* [Sismología Cuadrante Bolivia — EMSC / CSEM SeismicPortal (Europa)](datasets/eventos_sismicos.md) - Catálogo normalizado FDSN (`41,225` eventos, `2009-01-01` a `2026-12-25`) en CSV y Parquet.

## Variables

* [Índice de Variables y Schema Index](variables/index.md) - Definiciones semánticas Contract-First DRY enlazadas al contrato físico.

## Reglas

* [Fuente, Licencia y Reglas de Atribución](rules/fuente_y_atribucion.md) - Licenciamiento abierto, cobertura espacial, umbrales y atribución institucional obligatoria.

## Registro de Curación

* [Registro de Curación](log.md) - Bitácora cronológica del bundle.
