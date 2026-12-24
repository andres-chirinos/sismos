---
type: Concept
title: "Amenaza Sísmica"
description: "Caracterización numérica de la probabilidad de ocurrencia o excedencia de cierta intensidad sísmica o aceleración del suelo en un sitio y período determinados, integrando el glosario OSC y referencias PSHBO-475 / NBDS."
tags:
  - concepto
  - sismologia
  - amenaza
  - glosario-osc
  - letra-a
  - "TLP:CLEAR"
sources:
  - id: osc-cultura
    resource: "https://osc.org.bo/cultura/#tab-a"
    title: "Observatorio San Calixto — Glosario Sísmico (Letra A)"
  - id: glosario-csv
    resource: "/data/glosario_sismico.csv"
    title: "Glosario Sísmico del Observatorio San Calixto (datos tabulares)"
  - id: pubs-csv
    resource: "/data/publicaciones_osc.csv"
    title: "Catálogo Unificado de Publicaciones del Observatorio San Calixto"
  - id: osc-pshbo
    resource: "https://osc.org.bo/mapa-de-amenaza-sismica-probabilistca/"
    title: "Observatorio San Calixto — Mapa Probabilístico de Amenaza Sísmica de Bolivia (PSHBO-475)"
  - id: osc-nbds
    resource: "https://osc.org.bo/norma-boliviana-de-diseno-sismico/"
    title: "Observatorio San Calixto — Norma Boliviana de Diseño Sísmico (NBDS)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T19:00:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Amenaza Sísmica"
      en: "Seismic hazard"
    alt_label:
      es:
        - "Peligro sísmico"
      en:
        - "Earthquake hazard"
  relations:
    - predicate: skos:related
      path: /concepts/sismo.md
    - predicate: skos:related
      path: /concepts/curva_de_amenaza_sismica.md
    - predicate: skos:related
      path: /concepts/mapa_de_amenaza_sismica.md
    - predicate: skos:related
      path: /concepts/mapa_de_zonificacion_sismica.md
    - predicate: skos:related
      path: /concepts/probabilidad_de_excedencia.md
    - predicate: skos:related
      path: /concepts/periodo_de_retorno.md
    - predicate: skos:related
      path: /classifications/tipos_publicacion_osc.md
---

# Amenaza Sísmica

## Definición del Glosario OSC

> Es la caracterización numérica de la probabilidad estadística para la ocurrencia (o excedencia) de cierta intensidad sísmica (o aceleración del suelo) en un determinado sitio, durante un período determinado de tiempo.

Entrada integrada del glosario institucional del Observatorio San Calixto (letra `A`, `/cultura/#tab-a` y [data/glosario_sismico.csv](../data/glosario_sismico.csv)).[^osc-cultura][^glosario-csv]

## Instrumentos técnicos de referencia en Bolivia

El catálogo [data/publicaciones_osc.csv](../data/publicaciones_osc.csv) (clasificado bajo [Tipos de Publicación del Observatorio San Calixto](../classifications/tipos_publicacion_osc.md), familia `normativa_prevencion`) referencia los dos documentos oficiales centrales para la evaluación de amenaza y diseño sismorresistente en Bolivia, sin almacenar sus archivos PDF binarios en el repositorio:[^pubs-csv]

- **Mapa Probabilístico de Amenaza Sísmica de Bolivia (`PSHBO_475_OSC.pdf`, `id_publicacion: norm_pshbo_475`, 2019):** integra sismicidad cortical y de subducción en trece zonas sísmicas definidas sobre la distribución de epicentros y geología nacional (`11,831,770` bytes).[^osc-pshbo][^pubs-csv]
- **Norma Boliviana de Diseño Sísmico (`NBDS.pdf`, `id_publicacion: norm_nbds`, 2023):** marco normativo sismorresistente que recoge los aportes históricos de zonificación sísmica del OSC iniciados en 1976 (`9,853,206` bytes).[^osc-nbds][^pubs-csv]

## Conceptos relacionados

Para profundizar en los parámetros probabilísticos y productos cartográficos asociados, consulte [Curva de Amenaza Sísmica](curva_de_amenaza_sismica.md), [Mapa de Amenaza Sísmica](mapa_de_amenaza_sismica.md), [Mapa de Zonificación Sísmica](mapa_de_zonificacion_sismica.md), [Probabilidad de Excedencia](probabilidad_de_excedencia.md) y [Período de Retorno](periodo_de_retorno.md).

[^osc-cultura]: Observatorio San Calixto (OSC), glosario sísmico institucional (letra A), https://osc.org.bo/cultura/#tab-a.
[^glosario-csv]: Glosario sísmico tabular del OSC (`/data/glosario_sismico.csv`).
[^pubs-csv]: Catálogo unificado de publicaciones sísmicas del OSC (`/data/publicaciones_osc.csv`).
[^osc-pshbo]: Observatorio San Calixto (OSC), Mapa Probabilístico de Amenaza Sísmica de Bolivia (`PSHBO_475_OSC.pdf`), https://osc.org.bo/mapa-de-amenaza-sismica-probabilistca/.
[^osc-nbds]: Observatorio San Calixto (OSC), Norma Boliviana de Diseño Sísmico (`NBDS.pdf`), https://osc.org.bo/norma-boliviana-de-diseno-sismico/.
