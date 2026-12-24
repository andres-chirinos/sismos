---
type: Variable
title: "Región Base (`region_base`)"
description: "Definición semántica Contract-First del campo region_base con pautas de normalización textual, reparación de tildes en WordPress 2026 y mapeo hacia departamentos de Bolivia."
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
  - id: migracion-wp
    resource: "/rules/migracion_portal_wordpress_2026.md"
    title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  relations:
    - predicate: skos:closeMatch
      path: /classifications/departamentos_bolivia.md
---

# Región Base (`region_base`)

Registra la denominación geográfica textual del epicentro (provincia, departamento o país) tal como figura en los boletines del Observatorio San Calixto dentro de [Sismología de Bolivia](../datasets/sismologia_bolivia.md).[^contrato-dp]

Las reglas físicas del campo se especifican únicamente en [sismology.schema.json](../data/sismology.schema.json).[^contrato-dp] Para estandarizar los nueve departamentos bolivianos utilice [Departamentos de Bolivia (ISO 3166-2:BO)](../classifications/departamentos_bolivia.md).

## Advertencias Semánticas y Longitudinales

- **Corrupción histórica de acentos (`2009–2025`) y reparación en WordPress 2026:** En `sismology_historica` persisten cadenas truncadas del portal Joomla (`Potos`, `Per`, `Japn`, `uflo de Chavez`). El portal WordPress reparó acentos y `ñ` de manera retroactiva: `3,386` de los `4,775` registros superpuestos cambian en `region_base` entre ambos catálogos (por ejemplo, `Prov. Daniel Campos, Potos` -> `Prov. Daniel Campos, Potosí` y `Prov. uflo de Chavez, Santa Cruz.` -> `Prov. Ñuflo de Chavez, Santa Cruz.`). Los `276` guiones blandos invisibles `\u00AD` introducidos por WordPress fueron eliminados en `sismology` activo (y en `sanitize_ipi_text()`), mientras que `2` filas conservan mojibake `Ã` de origen (`ID=2636`: `Prov. Sur del PerÃº`, `ID=2816`: `Prov. ZudaÃ±es, Chuquisaca`).[^regimenes-osc][^migracion-wp]
- **Variaciones de prefijo `Prov.`:** Los boletines de diciembre de 2026 en Joomla omitían el prefijo `Prov.`, mientras que las fichas WordPress lo restauran en la mayoría de los encabezados (`Prov. Daniel Campos, Potosí`, `Prov. Nor Lípez, Potosí`), por lo que toda agregación por provincia o departamento debe normalizar tildes y prefijos.[^regimenes-osc][^migracion-wp]
- **Eventos fronterizos y fuera de Bolivia:** En `sismology_historica` existen `75` registros con topónimos extranjeros o fronterizos (`66` exclusivamente del exterior y `9` fronterizos con Bolivia; `48` filas caen fuera del bounding box de Bolivia). Para estadísticas estrictamente nacionales aplique el filtro espacial definido en [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md).[^regimenes-osc]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico de `sismology`.
[^regimenes-osc]: Diagnóstico de normalización de `region_base` y eventos internacionales en `/rules/regimenes_historicos_osc.md`.
[^migracion-wp]: Reparación retroactiva de tildes y prefijos en `/rules/migracion_portal_wordpress_2026.md`.
