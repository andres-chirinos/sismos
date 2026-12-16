---
okf_version: "0.3"
title: "Sismología de Bolivia — Observatorio San Calixto"
description: "Catálogo abierto y autoexplicativo de eventos sísmicos registrados en Bolivia por el Observatorio San Calixto (2009–2026), empaquetado bajo OKF v0.3 y ODKN v0.4."
license: "CC-BY-4.0"
x-odkn:
  base_uri: https://github.com/andres-chirinos/sismos/
  tlp_ceiling: TLP:CLEAR
  prefixes:
    dct: http://purl.org/dc/terms/
    dcat: http://www.w3.org/ns/dcat#
    skos: http://www.w3.org/2004/02/skos/core#
    wikidata: https://www.wikidata.org/wiki/
  type_map:
    Classification: data
    Crosswalk: data
---

# Sismología de Bolivia — Observatorio San Calixto

Paquete de conocimiento abierto (OKF v0.3 + ODKN v0.4) del catálogo histórico de eventos sísmicos registrados en Bolivia y su entorno regional por el Observatorio San Calixto (OSC) entre 2009 y 2026.

## Datasets

* [Sismología de Bolivia — Catálogo Histórico del Observatorio San Calixto](datasets/sismologia_bolivia.md) - Serie histórica tabular (`data/sismology.csv` y `data/sismology.parquet`) con contrato Frictionless Data Package, cobertura declarada y linaje de extracción.

## Conceptos de Dominio

* [Sismo](concepts/sismo.md) - Fenómeno geológico de liberación súbita de energía en la litosfera terrestre y contexto tectónico boliviano.
* [Escala de Richter](concepts/escala_richter.md) - Escala logarítmica de magnitud sísmica (`ML`) y uso operativo en los boletines del OSC.
* [Profundidad Focal](concepts/profundidad_focal.md) - Distancia vertical desde la superficie terrestre hasta el hipocentro y su significado geodinámico en los Andes.

## Clasificaciones

* [Categorías de Profundidad Focal](classifications/profundidad_focal_categorias.md) - Lista controlada de estratificación hipocentral (`superficial`, `intermedio`, `profundo`).
* [Departamentos de Bolivia (ISO 3166-2:BO)](classifications/departamentos_bolivia.md) - Catálogo de referencia de los nueve departamentos de Bolivia conforme a ISO 3166-2:BO.

## Variables

* [Magnitud (`magnitud`)](variables/magnitud.md) - Definición semántica Contract-First de la magnitud reportada por el OSC.
* [Profundidad (`profundidad`)](variables/profundidad.md) - Definición semántica y advertencias longitudinales de la profundidad focal numérica.
* [Región Base (`region_base`)](variables/region_base.md) - Denominación geográfica de los boletines OSC y pautas de normalización histórica.
* [Fecha y Hora de Registro (`fecha_hora_registro`)](variables/fecha_hora_registro.md) - Marca temporal local (`America/La_Paz`) y discontinuidad de cobertura previa a 2016.
* [Enlace de Detalle (`enlace_detalle`)](variables/enlace_detalle.md) - Identificador de boletín individual del OSC y relación con duplicaciones físicas.

## Computaciones

* [Resumen Sísmico Anual Deduplicado](computations/resumen_sismico_anual.md) - Consulta DuckDB para indicadores anuales con deduplicación física, filtro espacial opcional y desglose por profundidad focal.
* [Filtro de Sismos en Bolivia con Clasificación de Profundidad Focal](computations/filtro_sismos_bolivia.md) - Consulta DuckDB de eventos deduplicados dentro del territorio boliviano enriquecidos con categorías de profundidad.

## Reglas

* [Regímenes Históricos y Advertencias de Calidad del Catálogo OSC](rules/regimenes_historicos_osc.md) - Diagnóstico empírico de los seis regímenes históricos y quiebres de calidad (2009–2026).
* [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](rules/deduplicacion_y_filtro_espacial.md) - Criterios analíticos normativos para conteos físicos, estadísticas nacionales y preservación de nulos históricos.

## Registro de Curación

* [Registro de Curación](log.md) - Bitácora cronológica de cambios estructurales, migración a ODKN v0.4 y verificaciones del paquete.
