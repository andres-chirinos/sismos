---
type: Dataset
title: "Estaciones Sísmicas del Observatorio San Calixto"
description: "Catálogo de las 17 estaciones sísmicas permanentes del Observatorio San Calixto con prefijos FDSN (CHA_NET_LOC), sensores, canales, transmisión, coordenadas y enlaces a helicorders."
resource: "/data/estaciones_sismicas.csv"
status: draft
tags:
  - sismologia
  - bolivia
  - estaciones
  - fdsn
  - observatorio-san-calixto
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: osc-helis
    resource: "https://osc.org.bo/helis/"
    title: "Observatorio San Calixto — Red de Estaciones y Helicorders"
  - id: migracion-wp
    resource: "/rules/migracion_portal_wordpress_2026.md"
    title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Estaciones Sísmicas del Observatorio San Calixto"
      en: "San Calixto Observatory Seismic Stations"
    alt_label:
      es:
        - "Red sismológica OSC"
        - "Estaciones permanentes de Bolivia"
      en:
        - "OSC Permanent Seismic Network"
  coverage:
    spatial_bbox: [-68.60, -19.15, -60.07, -15.99]
  contracts:
    - path: /data/estaciones_sismicas.schema.json
      sha256: 3aaa599f473e267187ce183726a074eb280e90f3e6b2e9dd5a9d42da586398e2
      standard: tableschema/2.0
  distributions:
    - path: /data/estaciones_sismicas.csv
      sha256: 71c3e0ef58892eb9b239f2a1129a475da39dee487214e5b8c1e5a66f58c54208
      media_type: text/csv
      format: csv
      byte_size: 6703
    - path: /data/estaciones_sismicas.parquet
      sha256: f0fef9287bfc36a1a7cc6209773c08e2384a314315108f9993c9708b79403c03
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 10504
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://osc.org.bo/helis/"
      engine: python
      job: obs_san_calixto_extract.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /datasets/registros_helicorders.md
    - predicate: skos:related
      path: /concepts/estacion_sismica.md
    - predicate: skos:related
      path: /rules/migracion_portal_wordpress_2026.md
---

# Estaciones Sísmicas del Observatorio San Calixto

Catálogo de referencia de las `17` estaciones sísmicas permanentes publicadas en `https://osc.org.bo/helis/?est=<CODIGO>` (`AOEA`, `AOES`, `BBOB`, `BBOD`, `BBOE`, `BBOJ`, `BBOP`, `BBOR`, `BBOT`, `LPAZ`, `SIV`, `SOEA`, `SOEO`, `SOEP`, `SOET`, `SOEV` y `SOSC`), sin campos vacíos en sus `13` columnas.[^osc-helis][^contrato-dp] **La actualización automatizada queda suspendida desde el `2026-12-24`** por los Términos de Uso del OSC (`2026-12-21`, `§3`/`§5`), habilitable solo manualmente con autorización escrita (`osc@osc.org.bo`).

## Prefijos FDSN y Notas de Red

Cada estación incluye su prefijo real `STA_CHA_NET_LOC` extraído de la página de helicorders, agrupando `6` combinaciones `CHA_NET_LOC`: `HNZ_BV_00` (`2` acelerómetros), `SHZ_BV_--` (`5` corto período), `EHZ_BV_10` (`3` corto período), `SHZ_GT_10` (`1`: `LPAZ`, estación primaria CTBTO), `HHZ_BV_00` (`3` banda ancha) y `EHZ_BV_00` (`3` corto período).[^migracion-wp] No se almacenan fotografías binarias en Git; se enlaza la URL oficial en `url_foto`.

*Nota documental:* El registro institucional para `LPAZ` consigna la región `Milluni`, mientras que el encabezado gráfico del helicorder GIF imprime `(Zongo)`.

## Contratos Físicos y Distribuciones

Los tipos y restricciones residen en [estaciones_sismicas.schema.json](../data/estaciones_sismicas.schema.json) y [datapackage.yaml](../data/datapackage.yaml).[^contrato-dp] Este catálogo es referenciado por la clave foránea [Código de Estación (`codigo_estacion`)](../variables/codigo_estacion.md) en [Registros Diarios de Helicorders](registros_helicorders.md).

- `data/estaciones_sismicas.csv`: distribución tabular UTF-8 sin BOM (LF).
- `data/estaciones_sismicas.parquet`: espejo columnar tipado para DuckDB y Arrow.

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/estaciones_sismicas.schema.json`.
[^osc-helis]: Observatorio San Calixto (OSC), red de estaciones y sismogramas helicorder, https://osc.org.bo/helis/.
[^migracion-wp]: Detalle de la red de 17 estaciones y 6 prefijos FDSN en `/rules/migracion_portal_wordpress_2026.md`.
