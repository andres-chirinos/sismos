---
type: Variable
title: "Código de Estación (`codigo_estacion`)"
description: "Identificador FDSN/OSC de la estación sísmica que vincula los metadatos diarios de registros_helicorders con el catálogo estaciones_sismicas."
resource: "/data/datapackage.yaml#registros_helicorders/codigo_estacion"
tags:
  - variable
  - sismologia
  - estaciones
  - helicorders
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: osc-helis
    resource: "https://osc.org.bo/helis/"
    title: "Observatorio San Calixto — Estaciones y Helicorders"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/registros_helicorders.md
    - predicate: skos:related
      path: /datasets/estaciones_sismicas.md
    - predicate: skos:related
      path: /concepts/estacion_sismica.md
---

# Código de Estación (`codigo_estacion`)

Identifica cada estación permanente de la red sismológica del OSC (como `LPAZ`, `SIV`, `BBOP`, `SOEV`, `SOSC`) y opera como clave foránea desde [Registros Diarios de Helicorders](../datasets/registros_helicorders.md) hacia [Estaciones Sísmicas del OSC](../datasets/estaciones_sismicas.md) (`17` estaciones).[^contrato-dp][^osc-helis]

Su patrón y restricciones residen en [registros_helicorders.schema.json](../data/registros_helicorders.schema.json).[^contrato-dp] Para contexto de sensores, canales, transmisión y prefijos FDSN, consulte [Estación Sísmica](../concepts/estacion_sismica.md).

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/registros_helicorders.schema.json`.
[^osc-helis]: Red permanente de 17 estaciones del OSC, https://osc.org.bo/helis/.
