---
type: Variable
title: "Región Base (`region_base`)"
description: "Definición semántica Contract-First del campo region_base con pautas de normalización textual y mapeo hacia departamentos de Bolivia."
resource: "/data/datapackage.yaml#sismology/region_base"
tags:
  - variable
  - sismologia
  - geografia
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: regimenes-osc
    resource: "/rules/regimenes_historicos_osc.md"
    title: "Regímenes Históricos y Advertencias de Calidad del Catálogo OSC"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
x-odkn:
  relations:
    - predicate: skos:closeMatch
      path: /classifications/departamentos_bolivia.md
---

# Región Base (`region_base`)

Registra la denominación geográfica textual del epicentro (provincia, departamento o país) tal como figura en los boletines del Observatorio San Calixto dentro de [Sismología de Bolivia](../datasets/sismologia_bolivia.md).[^contrato-dp]

Las reglas físicas del campo se especifican únicamente en [sismology.schema.json](../data/sismology.schema.json).[^contrato-dp] Para estandarizar los nueve departamentos bolivianos utilice [Departamentos de Bolivia (ISO 3166-2:BO)](../classifications/departamentos_bolivia.md).

## Advertencias Semánticas y Longitudinales

- **Corrupción histórica de acentos (`2009–2025`):** Hasta finales de `2025`, el portal del OSC omitía letras acentuadas produciendo variantes truncadas como `Potos`, `Per` o `Japn`; entre finales de `2025` y `2026` las tildes se restablecieron (`Potosí`, `Lípez`).[^regimenes-osc]
- **Cambio de prefijo desde diciembre de 2026:** Los boletines recientes omiten el prefijo `Prov.` (por ejemplo, `Daniel Campos, Potosí` frente a `Prov. Daniel Campos, Potosí`), por lo que toda agregación por provincia o departamento requiere normalización previa de tildes, truncamientos y prefijos.[^regimenes-osc]
- **Eventos fuera de Bolivia:** Incluye `79` registros correspondientes a países vecinos o grandes telesismos internacionales; para estadísticas estrictamente nacionales aplique el filtro espacial definido en [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md).[^regimenes-osc]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico de `sismology`.
[^regimenes-osc]: Diagnóstico de normalización de `region_base` y eventos internacionales en `/rules/regimenes_historicos_osc.md`.
