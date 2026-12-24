---
type: Variable
title: "Tipo de Documento (`tipo_documento`)"
description: "Clasificador controlado de las cinco familias documentales sísmicas en publicaciones_osc, enlazado de forma exacta a tipos_publicacion_osc."
resource: "/data/datapackage.yaml#publicaciones_osc/tipo_documento"
tags:
  - variable
  - publicaciones
  - clasificacion
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: clf-pubs
    resource: "/classifications/tipos_publicacion_osc.md"
    title: "Tipos de Publicación del Observatorio San Calixto"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  relations:
    - predicate: dct:conformsTo
      path: /classifications/tipos_publicacion_osc.md
    - predicate: skos:exactMatch
      path: /classifications/tipos_publicacion_osc.md
    - predicate: skos:related
      path: /datasets/publicaciones_osc.md
---

# Tipo de Documento (`tipo_documento`)

Tipifica cada registro del catálogo unificado [Publicaciones y Documentación del OSC](../datasets/publicaciones_osc.md) (`214` documentos sísmicos) en una de las cinco familias controladas definidas en [Tipos de Publicación del Observatorio San Calixto](../classifications/tipos_publicacion_osc.md).[^contrato-dp][^clf-pubs]

## Conformidad Exacta con la Clasificación

Los cinco valores observados en `data/publicaciones_osc.csv` coinciden al `100%` con los códigos de `classifications/tipos_publicacion_osc.csv` (`informe_sismico`, `boletin_mensual`, `boletin_anual`, `boletin_especial`, `normativa_prevencion`), habilitando cruces estrictos (`dct:conformsTo` + `skos:exactMatch`).[^clf-pubs]

Las restricciones `enum` y tipos físicos residen exclusivamente en [publicaciones_osc.schema.json](../data/publicaciones_osc.schema.json).[^contrato-dp]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/publicaciones_osc.schema.json`.
[^clf-pubs]: Lista controlada oficial en `/classifications/tipos_publicacion_osc.md`.
