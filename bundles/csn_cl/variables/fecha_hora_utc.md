---
type: Variable
title: "Fecha y Hora de Origen UTC (`fecha_hora_utc`)"
description: "Marca temporal de origen en UTC (YYYY-MM-DD HH:MM:SS) utilizada como eje de sincronización y triangulación multiagencia en Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436)."
resource: "/data/datapackage.yaml#fdsn_events/fecha_hora_utc"
tags:
  - variable
  - csn_cl
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología Cuadrante Bolivia — CSN Chile Relocalizado 2009–2020 (Zenodo)"
  - id: fuente-oficial
    resource: "https://zenodo.org/records/13146436"
    title: "Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:32:02Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/eventos_sismicos.md
---

# Fecha y Hora de Origen UTC (`fecha_hora_utc`)

Constituye la columna temporal canónica única del esquema tabular para compatibilidad con `odkn profile` y sirve como eje principal de emparejamiento espacio-temporal con los demás bundles del catálogo.[^fuente-oficial]

El tipo físico, formato y restricciones residen exclusivamente en [`fdsn_events.schema.json`](../data/fdsn_events.schema.json).[^contrato-dp]

[^contrato-dp]: Contrato físico del paquete en `/data/datapackage.yaml`.
[^fuente-oficial]: Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436), https://zenodo.org/records/13146436.
