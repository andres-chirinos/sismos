---
type: Concept
title: "Escala de Richter"
description: "Escala logarítmica de magnitud local (ML) utilizada para cuantificar la amplitud de las ondas y la energía liberada por un sismo."
tags:
  - concepto
  - sismologia
  - magnitud
  - skos
  - "TLP:CLEAR"
sources:
  - id: wikidata-q38053
    resource: "https://www.wikidata.org/wiki/Q38053"
    title: "Wikidata: Richter magnitude scale (Q38053)"
  - id: osc-portal
    resource: "https://www.osc.org.bo"
    title: "Fundación Privada de Fieles Observatorio San Calixto (OSC)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T19:00:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Escala de Richter"
      en: "Richter magnitude scale"
    alt_label:
      es:
        - "ML"
        - "Magnitud local"
        - "Escala de magnitud local"
      en:
        - "ML"
        - "Local magnitude scale"
  relations:
    - predicate: skos:exactMatch
      ref: wikidata:Q38053
    - predicate: skos:related
      path: /concepts/sismo.md
    - predicate: skos:related
      path: /concepts/escala_de_richter.md
    - predicate: skos:related
      path: /concepts/magnitud.md
    - predicate: skos:related
      path: /concepts/magnitud_local_ml.md
    - predicate: skos:related
      path: /variables/magnitud.md
---

# Escala de Richter

La **escala sismológica de Richter**, también conocida como escala de **magnitud local (`ML`)**, es una escala logarítmica que asigna un valor numérico continuo para cuantificar el tamaño de un [Sismo](sismo.md) a partir de la amplitud máxima registrada en sismógrafos.[^wikidata-q38053]

## Propiedades logarítmicas

Debido a su naturaleza logarítmica en base 10, un incremento de `1.0` unidad en la escala (por ejemplo, de `4.0` a `5.0`) equivale a una amplitud de onda sísmica diez veces mayor y a aproximadamente `31.6` veces más energía sísmica liberada.[^wikidata-q38053] Por esta razón, los promedios aritméticos de magnitud resumen la distribución estadística de los eventos del catálogo, pero no representan un promedio lineal de energía liberada.

## Uso operativo en el catálogo OSC

En el conjunto de datos [Sismología de Bolivia](../datasets/sismologia_bolivia.md), los valores numéricos de tamaño del evento se registran en la variable [Magnitud](../variables/magnitud.md).[^osc-portal] El catálogo del Observatorio San Calixto no publica una columna separada para el tipo de escala de magnitud; aunque el uso común y la documentación histórica la refieren como escala de Richter (`ML`), los boletines operativos combinan magnitud local (`ML`), magnitud de ondas de cuerpo (`Mb`) y, en grandes telesismos, magnitud de momento (`Mw`), distinción que ocasionalmente aparece anotada en texto libre dentro de `observaciones`.[^osc-portal]

Para las entradas textuales del glosario institucional del OSC, consulte [Escala de Richter (glosario OSC)](escala_de_richter.md), [Magnitud](magnitud.md) y [Magnitud Local (Ml)](magnitud_local_ml.md).

[^wikidata-q38053]: Wikidata — Richter magnitude scale (`Q38053`), https://www.wikidata.org/wiki/Q38053.
[^osc-portal]: Observatorio San Calixto (OSC), reportes y boletines sísmicos diarios de Bolivia, https://www.osc.org.bo.
