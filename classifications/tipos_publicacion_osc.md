---
type: Classification
title: "Tipos de Publicación del Observatorio San Calixto"
description: "Lista controlada de las cinco familias documentales sísmicas catalogadas en data/publicaciones_osc.csv (columna tipo_documento)."
resource: "/classifications/tipos_publicacion_osc.csv"
tags:
  - clasificador
  - publicaciones
  - documentacion
  - osc-2026
  - "TLP:CLEAR"
sources:
  - id: dp-clasificaciones
    resource: "/classifications/datapackage.yaml"
    title: "Data Package de Clasificaciones de Referencia — Sismología de Bolivia"
  - id: osc-docs
    resource: "https://osc.org.bo/documentacion/"
    title: "Observatorio San Calixto — Documentación (Informes, Boletines Mensuales y Anuales)"
  - id: osc-pubs
    resource: "https://osc.org.bo/publicaciones/"
    title: "Observatorio San Calixto — Boletines Especiales"
  - id: pubs-csv
    resource: "/data/publicaciones_osc.csv"
    title: "Catálogo Unificado de Publicaciones del Observatorio San Calixto"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T19:00:00Z"
x-odkn:
  metadata:
    - path: /classifications/datapackage.yaml
      sha256: 447fe2203087c8c1d4d3bb7f0c333162c96d920b6fe1ef80e9dacd9253287a83
      standard: datapackage/2.0
  contracts:
    - path: /classifications/tipos_publicacion_osc.schema.json
      sha256: 8680b9376f5f0a5c176fb0ffdcb2c8f07168be91c85c672170bc9fb0a93e0c88
      standard: tableschema/2.0
  distributions:
    - path: /classifications/tipos_publicacion_osc.csv
      sha256: b3c8b479c2d6b467d9d7562255b636f4eab60b2d1de0e01fe0d5e20e36aca312
      media_type: text/csv
      format: csv
      byte_size: 1065
  relations:
    - predicate: skos:related
      path: /concepts/amenaza_sismica.md
---

# Tipos de Publicación del Observatorio San Calixto

Lista controlada que tipifica las cinco familias documentales sísmicas reunidas en [data/publicaciones_osc.csv](../data/publicaciones_osc.csv) (`214` documentos en total, sin almacenar archivos PDF binarios en el repositorio): informes sísmicos (`informe_sismico`), boletines mensuales (`boletin_mensual`), boletines anuales (`boletin_anual`), boletines especiales (`boletin_especial`) y normativa/amenaza/prevención sísmica (`normativa_prevencion`).[^dp-clasificaciones][^osc-docs][^osc-pubs][^pubs-csv]

## Contrato y Alcance

Los códigos, etiquetas, vigencias y descripciones residen exclusivamente en `tipos_publicacion_osc.csv` bajo el contrato [tipos_publicacion_osc.schema.json](tipos_publicacion_osc.schema.json), sin duplicación tabular en Markdown.[^dp-clasificaciones]

La familia `normativa_prevencion` incluye los cuatro documentos técnicos y educativos de índole sísmica (`NBDS.pdf`, `PSHBO_475_OSC.pdf`, `guia_orientacion_sismos.pdf` y `plan_familiar_emergencias.pdf`) y **excluye** el documento institucional de protección no sísmico (`politicas_prevencion.pdf` de `/prevencion/`).[^pubs-csv] Para el contexto técnico de `PSHBO_475_OSC.pdf` y `NBDS.pdf`, consulte [Amenaza Sísmica](../concepts/amenaza_sismica.md).

[^dp-clasificaciones]: Data Package (`/classifications/datapackage.yaml`) y Table Schema de `tipos_publicacion_osc.csv`.
[^osc-docs]: Observatorio San Calixto (OSC), sección de documentación (`informes`, `boletines mensuales` y `anuales`), https://osc.org.bo/documentacion/.
[^osc-pubs]: Observatorio San Calixto (OSC), publicaciones y boletines especiales, https://osc.org.bo/publicaciones/.
[^pubs-csv]: Catálogo tabular de publicaciones sísmicas del OSC (`/data/publicaciones_osc.csv`).
