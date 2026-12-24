---
type: Dataset
title: "Detecciones Sísmicas Preliminares (auto_bul)"
description: "Registro acumulativo (append-only) de detecciones automáticas preliminares publicadas por el Observatorio San Calixto en /detalle-auto/?ID=<N>."
resource: "/data/sismology_preliminar.csv"
status: draft
tags:
  - sismologia
  - bolivia
  - preliminar
  - auto-bul
  - observatorio-san-calixto
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: osc-auto-bul
    resource: "https://osc.org.bo/detalle-auto/?ID=1"
    title: "Observatorio San Calixto — Fichas de Detección Automática Preliminar (auto_bul)"
  - id: migracion-wp
    resource: "/rules/migracion_portal_wordpress_2026.md"
    title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Detecciones Sísmicas Preliminares (auto_bul)"
      en: "Preliminary Automatic Seismic Detections (auto_bul)"
    alt_label:
      es:
        - "Boletines automáticos preliminares OSC"
        - "Eventos preliminares auto_bul"
      en:
        - "OSC Preliminary Earthquake Alerts"
  coverage:
    temporal:
      start: "2026-08-20T19:05:13Z"
      end: "2026-12-23T09:11:11Z"
      accrual_periodicity: null
    spatial_bbox: [-88.45, -40.94, -62.82, -15.86]
  contracts:
    - path: /data/sismology_preliminar.schema.json
      sha256: 16e15af345ddb297c03fa11d7f9928f23c2d16c6c63ef8506aba08951462cafd
      standard: tableschema/2.0
  distributions:
    - path: /data/sismology_preliminar.csv
      sha256: d403bbefb2c898b664811d64c5c50586987f788673820c9d5d0925fe8cd7e9e5
      media_type: text/csv
      format: csv
      byte_size: 21411
    - path: /data/sismology_preliminar.parquet
      sha256: affa63f534dbcf4f886bdae3e518397b44df41ecc50940a89093425f14d0c913
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 14691
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://osc.org.bo/detalle-auto/?ID=1"
      engine: python
      job: obs_san_calixto_extract.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /concepts/deteccion_sismica_preliminar.md
    - predicate: skos:related
      path: /concepts/intensidad_mercalli.md
    - predicate: skos:related
      path: /rules/migracion_portal_wordpress_2026.md
---

# Detecciones Sísmicas Preliminares (`auto_bul`)

Serie acumulativa (*append-only*) de detecciones automáticas **no revisadas** publicadas por el Observatorio San Calixto (OSC) bajo la etiqueta `PRELIMINAR` en `https://osc.org.bo/detalle-auto/?ID=<id_preliminar>`.[^osc-auto-bul][^migracion-wp] El conjunto actual contiene `44` registros (`ID=1..49`, con huecos de numeración en `[18, 19, 20, 21, 48]`), abarcando desde `2026-08-20 19:05:13` hasta `2026-12-23 09:11:11` UTC (`2026-08-20 15:05:13` a `2026-12-23 05:11:11` hora local `America/La_Paz`).[^contrato-dp]

> **Estado de sincronización (`2026-12-24`):** **extracción automatizada suspendida** (`accrual_periodicity: null`) por los Términos de Uso del OSC (`2026-12-21`, `§3`/`§5`), pendiente de autorización previa por escrito (`osc@osc.org.bo`).

## Política *Append-Only* y Uso Analítico

- El extractor **nunca elimina** detecciones preliminares previas aunque posteriormente sean retiradas o promovidas en el portal.
- Los valores de magnitud, profundidad y localización son preliminares y **no deben mezclarse** directamente con los conteos oficiales de [Sismología de Bolivia (Catálogo Activo)](sismologia_bolivia.md).
- Para emparejar eventos automáticos con sus contrapartes validadas por ventana espacio-temporal, utilice [Cruce de Detecciones Preliminares vs. Eventos Validados](../computations/cruce_preliminares_vs_validados.md) y consulte el concepto [Detección Sísmica Preliminar](../concepts/deteccion_sismica_preliminar.md).
- **Duplicados de origen en `auto_bul`:** Se preservan fielmente `5` grupos de ráfagas duplicadas aguas arriba por firma física `(fecha_hora_utc, magnitud, profundidad, latitud, longitud)`: `[1..4]`, `[6, 7]`, `[8..14]`, `[16, 17]` y `[25, 27]` (`17` filas correspondientes a `5` detecciones únicas; `1..2` vs. `3..4` difieren solo en la tilde de `Potosí` y `16` vs. `17` solo en `observaciones`).

## Contratos Físicos y Distribuciones

Los tipos, restricciones y patrón temporal único (`fecha_hora_utc`) residen en [sismology_preliminar.schema.json](../data/sismology_preliminar.schema.json) y [datapackage.yaml](../data/datapackage.yaml).[^contrato-dp] El archivo multi-recurso `data/datapackage.yaml` se cita en `sources[]` y se omite de `x-odkn.metadata[]` para evitar colisiones de perfilado temporal en `odkn profile`.

- `data/sismology_preliminar.csv`: distribución tabular UTF-8 sin BOM (LF).
- `data/sismology_preliminar.parquet`: espejo columnar tipado para DuckDB y Arrow.

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/sismology_preliminar.schema.json`.
[^osc-auto-bul]: Observatorio San Calixto (OSC), endpoint de boletines automáticos preliminares `auto_bul`, https://osc.org.bo/detalle-auto/?ID=1.
[^migracion-wp]: Contexto de incorporación de `auto_bul` en `/rules/migracion_portal_wordpress_2026.md`.
