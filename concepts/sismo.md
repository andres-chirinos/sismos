---
type: Concept
title: "Sismo"
description: "Fenómeno geológico caracterizado por la liberación súbita de energía en la litosfera terrestre que genera ondas sísmicas."
tags:
  - concepto
  - sismologia
  - skos
  - "TLP:CLEAR"
sources:
  - id: wikidata-q7944
    resource: "https://www.wikidata.org/wiki/Q7944"
    title: "Wikidata: Earthquake (Q7944)"
  - id: osc-portal
    resource: "https://www.osc.org.bo"
    title: "Fundación Privada de Fieles Observatorio San Calixto (OSC)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T19:00:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Sismo"
      en: "Earthquake"
    alt_label:
      es:
        - "Terremoto"
        - "Temblor"
        - "Seísmo"
      en:
        - "Tremor"
        - "Seismic event"
  relations:
    - predicate: skos:exactMatch
      ref: wikidata:Q7944
    - predicate: skos:related
      path: /concepts/escala_richter.md
    - predicate: skos:related
      path: /concepts/profundidad_focal.md
    - predicate: skos:related
      path: /concepts/intensidad_mercalli.md
    - predicate: skos:related
      path: /concepts/amenaza_sismica.md
    - predicate: skos:related
      path: /concepts/sismo_temblor_terremoto.md
    - predicate: skos:narrower
      path: /datasets/sismologia_bolivia.md
---

# Sismo

Un **sismo** (también denominado terremoto, temblor o seísmo) es el resultado de la liberación súbita de energía acumulada en la corteza o el manto superior terrestre, la cual se propaga en forma de ondas sísmicas y se manifiesta en la superficie mediante vibraciones o desplazamientos del suelo.[^wikidata-q7944]

## Contexto sísmico en Bolivia

En Bolivia, la actividad sísmica responde principalmente a la convergencia tectónica entre la placa oceánica de Nazca y la placa continental Sudamericana, proceso que origina tanto sismos corticales superficiales en fallas andinas y subandinas como sismos de subducción de profundidad intermedia y profunda bajo el Altiplano y los valles orientales.[^osc-portal] El monitoreo instrumental continuo de estos eventos y la publicación de boletines diarios corresponde al Observatorio San Calixto (OSC), fuente primaria del catálogo [Sismología de Bolivia](../datasets/sismologia_bolivia.md).[^osc-portal]

## Caracterización y conceptos relacionados

Cada evento sísmico registrado se caracteriza operativamente por su localización geográfica (epicentro), su instante de ocurrencia, su tamaño medido mediante escalas de magnitud como la [Escala de Richter](escala_richter.md), su [Profundidad Focal](profundidad_focal.md) y su percepción en superficie mediante la [Intensidad de Mercalli Modificada (MM)](intensidad_mercalli.md).[^wikidata-q7944] La combinación de magnitud, profundidad focal y condiciones locales determina la energía percibida en superficie y la [Amenaza Sísmica](amenaza_sismica.md) sobre poblaciones e infraestructura.[^osc-portal] Para la entrada textual correspondiente del glosario institucional del OSC, consulte [Sismo (temblor, terremoto)](sismo_temblor_terremoto.md).

[^wikidata-q7944]: Wikidata — Earthquake (`Q7944`), https://www.wikidata.org/wiki/Q7944.
[^osc-portal]: Observatorio San Calixto (OSC), red sismológica nacional y boletines diarios de Bolivia, https://www.osc.org.bo.
