---
type: Dataset
title: "Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)"
description: "Línea base congelada e inmutable del catálogo sísmico extraído del portal Joomla retirado del Observatorio San Calixto (4,777 filas, ID=1..5602, 2009-04-18 a 2026-12-21)."
resource: "/data/sismology_historica.csv"
status: draft
tags:
  - sismologia
  - bolivia
  - observatorio-san-calixto
  - historico
  - congelado
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: osc-portal-legado
    resource: "https://www.osc.org.bo"
    title: "Observatorio San Calixto — Portal Joomla retirado (hasta 2026-12-21)"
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
  labels:
    pref_label:
      es: "Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)"
      en: "Bolivia Seismology — Frozen Historical Catalog (Joomla Portal 2009–2026)"
    alt_label:
      es:
        - "Catálogo sísmico histórico OSC congelado"
        - "Línea base Joomla de sismos de Bolivia"
      en:
        - "Frozen OSC Joomla Earthquake Catalog"
  in_series:
    path: /datasets/sismologia_bolivia.md
    position: 1
  coverage:
    temporal:
      start: "2009-04-18T11:29:00-04:00"
      end: "2026-12-21T21:04:57-04:00"
      accrual_periodicity: null
    spatial_bbox: [-69.64, -22.90, -57.45, -9.67]
  contracts:
    - path: /data/sismology_historica.schema.json
      sha256: 3bff464957ea5f9b4f3bd065a734942f9644de95284e43d936ca71c1dc3deb45
      standard: tableschema/2.0
  distributions:
    - path: /data/sismology_historica.csv
      sha256: 480a4dccb4ba387d194a2a86390cf076db60e38f41ac4702014049505233aaab
      media_type: text/csv
      format: csv
      byte_size: 2399477
    - path: /data/sismology_historica.parquet
      sha256: b1d89862e38dbb93b5be7bf82af912c852291575ead07a16a1eb02a60ccbc48a
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 411572
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://www.osc.org.bo"
      engine: python
      job: obs_san_calixto_extract.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /concepts/sismo.md
    - predicate: skos:related
      path: /concepts/escala_richter.md
    - predicate: skos:related
      path: /concepts/profundidad_focal.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_categorias.md
    - predicate: skos:related
      path: /rules/regimenes_historicos_osc.md
    - predicate: skos:related
      path: /rules/migracion_portal_wordpress_2026.md
---

# Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)

Línea base **congelada e inmutable** (descontinuada tras el cierre del portal Joomla) obtenida del commit `2b1b2d1` de este repositorio, que preserva íntegramente las `4,777` filas (`ID=1..5602`, `2009-04-18 11:29:00` a `2026-12-21 21:04:57`, hora local `America/La_Paz`, UTC-4) capturadas del sitio histórico del Observatorio San Calixto (OSC).[^osc-portal-legado][^migracion-wp] El recuadro espacial declarado corresponde a Bolivia (`[-69.64, -22.90, -57.45, -9.67]`), aunque `48` registros regionales y telesismos se ubican fuera de ese límite.

> **Estado de actualización:** `congelado / descontinuado` (`accrual_periodicity: null`). El pipeline programado `obs_san_calixto_extract.py` nunca modifica `data/sismology_historica.{csv,parquet,schema.json}` ni este documento. Para eventos nuevos y actualizados, utilice la serie activa [Sismología de Bolivia (Portal WordPress)](sismologia_bolivia.md) o la consulta unificada [Catálogo Sísmico Unificado](../computations/catalogo_sismico_unificado.md).

## Por qué se conserva este catálogo

La migración del OSC a WordPress en diciembre de 2026 retiró atributos y registros que solo existen en esta instantánea histórica:[^migracion-wp]

- `responsable` (`4,772` filas pobladas, `5` vacías) — eliminado del nuevo portal.
- `referencias` (`1,781` filas pobladas, `2,996` vacías; `100%` en `2023–2026`) — eliminado del nuevo portal.
- Dos eventos eliminados del portal activo: `ID=5537` (`2026-11-14`, `M 5.0`, Prov. Aniceto Arce, Tarija) e `ID=5539` (`2026-11-16`, `M 5.0`, Prov. Franz Tamayo, La Paz).
- `4,529` filas con coordenadas de `>= 3` decimales (incluidos `ID=367` y `ID=368` con latitud de 4 decimales: `-21.0489, -67.438`).
- URL original de Joomla en `enlace_detalle_legado` junto con la URL actualizada `https://osc.org.bo/detalle-sismo/?ID=<id_evento>` en `enlace_detalle`.

## Contratos Físicos y Distribuciones

Conforme a *Contract-First DRY*, los tipos y restricciones de columnas residen exclusivamente en [sismology_historica.schema.json](../data/sismology_historica.schema.json) y [datapackage.yaml](../data/datapackage.yaml).[^contrato-dp] Este archivo `data/datapackage.yaml` se cita en `sources[]` (y no en `x-odkn.metadata[]`) para evitar colisiones de nombres de columna temporal durante `odkn profile`.

- `data/sismology_historica.csv`: distribución tabular UTF-8 sin BOM (LF).
- `data/sismology_historica.parquet`: espejo columnar tipado para DuckDB y Arrow.

## Reglas y Computaciones Relacionadas

- [Regímenes Históricos y Advertencias de Calidad del Catálogo OSC](../rules/regimenes_historicos_osc.md) (`309` profundidades nulas en `2009–2015`; `18` grupos duplicados / `19` filas redundantes -> `4,758` eventos físicos únicos).[^regimenes-osc]
- [Migración del Portal Joomla a WordPress OSC (diciembre de 2026)](../rules/migracion_portal_wordpress_2026.md).[^migracion-wp]
- [Catálogo Sísmico Unificado (Histórico Joomla + Activo WordPress)](../computations/catalogo_sismico_unificado.md) — `FULL OUTER JOIN` sobre `id_evento` (`4,814` registros únicos por ID).

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/sismology_historica.schema.json`.
[^osc-portal-legado]: Portal histórico Joomla del Observatorio San Calixto (OSC), https://www.osc.org.bo (snapshot del repositorio en el commit `2b1b2d1`).
[^regimenes-osc]: Diagnóstico empírico de regímenes y anomalías en `/rules/regimenes_historicos_osc.md`.
[^migracion-wp]: Detalle del corte Joomla a WordPress en `/rules/migracion_portal_wordpress_2026.md`.
