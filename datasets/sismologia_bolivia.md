---
type: Dataset
title: "Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)"
description: "Catálogo activo de eventos sísmicos validados extraídos del portal WordPress del Observatorio San Calixto (ID=1..5605+, 2009–2026), con intensidad MM, marca temporal UTC y textos con tildes reparadas."
resource: "/data/sismology.csv"
status: draft
tags:
  - sismologia
  - bolivia
  - observatorio-san-calixto
  - geofisica
  - wordpress-2026
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: osc-portal
    resource: "https://osc.org.bo/sismicidad/"
    title: "Observatorio San Calixto — Mapa y Detalle de Sismicidad (WordPress)"
  - id: regimenes-osc
    resource: "/rules/regimenes_historicos_osc.md"
    title: "Regímenes Históricos y Advertencias de Calidad del Catálogo OSC"
  - id: migracion-wp
    resource: "/rules/migracion_portal_wordpress_2026.md"
    title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
  - id: serie-historica
    resource: "/datasets/sismologia_bolivia_historica.md"
    title: "Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)"
      en: "Bolivia Seismology — Active Catalog (OSC WordPress Portal)"
    alt_label:
      es:
        - "Catálogo sísmico activo de Bolivia"
        - "Registro de sismos OSC WordPress"
      en:
        - "Bolivia Active Earthquake Catalog"
        - "OSC WordPress Seismic Bulletins"
  in_series:
    path: /datasets/sismologia_bolivia_historica.md
    position: 2
  coverage:
    temporal:
      start: "2009-04-18T15:29:00Z"
      end: "2026-12-23T09:11:12Z"
      accrual_periodicity: null
    spatial_bbox: [-69.64, -22.90, -57.45, -9.67]
  contracts:
    - path: /data/sismology.schema.json
      sha256: d9f40baa79f207f07ebb2ecb4c8d3268bccfe8ee7bebe9f615eb90c1d9a20e4a
      standard: tableschema/2.0
  distributions:
    - path: /data/sismology.csv
      sha256: 7f526fb3857d044598a0133b2657a26113b50533514a626f1ac7539c6467d71f
      media_type: text/csv
      format: csv
      byte_size: 2304077
    - path: /data/sismology.parquet
      sha256: f9777c21c348c7ca11854244fd276b199a7b8b75d7562a6ee29cc45fa701634d
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 449117
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://osc.org.bo/sismicidad/"
      engine: python
      job: obs_san_calixto_extract.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /datasets/sismologia_bolivia_historica.md
    - predicate: skos:related
      path: /datasets/sismologia_preliminar.md
    - predicate: skos:related
      path: /datasets/publicaciones_osc.md
    - predicate: skos:related
      path: /concepts/sismo.md
    - predicate: skos:related
      path: /concepts/escala_richter.md
    - predicate: skos:related
      path: /concepts/profundidad_focal.md
    - predicate: skos:related
      path: /concepts/intensidad_mercalli.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_categorias.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_osc_2026.md
    - predicate: skos:related
      path: /rules/migracion_portal_wordpress_2026.md
    - predicate: skos:related
      path: /rules/federacion_fuentes_triangulacion_bolivia.md
---

# Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)

Catálogo de eventos sísmicos validados extraídos de las páginas individuales `https://osc.org.bo/detalle-sismo/?ID=<id_evento>` del nuevo portal WordPress del Observatorio San Calixto (OSC), usando el manifiesto AJAX `osc_mapa_datos` para detección incremental de cambios.[^osc-portal][^migracion-wp] El conjunto actual reúne `4,812` filas (`ID=1..5605`), con cobertura temporal UTC desde `2009-04-18 15:29:00` hasta `2026-12-23 09:11:12` (hora local `2009-04-18 11:29:00` a `2026-12-23 05:11:12`, `America/La_Paz`, UTC-4).[^contrato-dp]

> **Estado de sincronización (`2026-12-24`):** **extracción automatizada suspendida** (`accrual_periodicity: null`) en cumplimiento de los Términos y Condiciones de Uso de `osc.org.bo` (`2026-12-21`, `§3` y `§5`), a la espera de permiso previo por escrito (`osc@osc.org.bo`). Para monitoreo continuo abierto y triangulación multiagencia en el cuadrante cercano a Bolivia, consulte [Federación de Fuentes Sísmicas Abiertas para Triangulación alrededor de Bolivia](../rules/federacion_fuentes_triangulacion_bolivia.md).

Aunque `spatial_bbox` declara el territorio de Bolivia (`[-69.64, -22.90, -57.45, -9.67]`), el catálogo incluye `48` eventos regionales y telesismos fuera de dicho recuadro.

## Novedades y Diferencias frente al Histórico Congelado

Respecto de [Sismología de Bolivia — Catálogo Histórico Congelado](sismologia_bolivia_historica.md) (`4,777` filas):[^serie-historica][^migracion-wp]

- **Campos añadidos:** `intensidad_mm` (Mercalli Modificada, con normalización `ucwords` del portal WordPress), `fecha_hora_utc` (columna temporal canónica en UTC), `informe_sismico_id` (`68` enlaces FK verificados al `100%` contra [Publicaciones OSC](publicaciones_osc.md)) y `capturado_en`.
- **Textos reparados:** `3,386` filas superpuestas presentan cambios en `region_base` respecto del snapshot Joomla (restauración de tildes y `ñ`, además de ajustes de prefijo `Prov.`).
- **Solapamiento y unión:** `4,775` IDs coinciden en ambos catálogos (`enlace_detalle_legado` poblado); `37` IDs existen solo en el portal activo (`36` huecos históricos `<= 5602` más `ID=5605`) y `2` IDs fueron retirados en vivo (`[5537, 5539]`), dando una unión total de `4,814` registros únicos por `id_evento`.
- **Precisión de coordenadas:** `4,562` filas conservan `>= 3` decimales (incluidos `ID=367` y `ID=368` con 4 decimales en latitud), mientras que la mayoría de los eventos recientes de diciembre de 2026 (`21` de `29` filas en `2026-12`, incluidos `ID>=5583`) se publican con 2 decimales.
- **Discrepancia puntual detectada:** En `ID=5506`, la ficha `/detalle-sismo/?ID=5506` reporta `2026-10-21 16:09:43` e intensidad `No procesada`, mientras que el informe PDF asociado (`informe_5506`) consigna `05:01:24 (local)` y `III - IV M.M.`.

## Contratos Físicos y Distribuciones

Conforme a *Contract-First DRY*, los tipos y restricciones de columnas residen exclusivamente en [sismology.schema.json](../data/sismology.schema.json) y [datapackage.yaml](../data/datapackage.yaml).[^contrato-dp] El archivo multi-recurso `data/datapackage.yaml` se cita en `sources[]` y **no** en `x-odkn.metadata[]` para prevenir colisiones de columnas temporales entre `sismology` (`fecha_hora_utc`) y `sismology_historica` (`fecha_hora_registro`) al ejecutar `odkn profile`.

- `data/sismology.csv`: distribución tabular UTF-8 sin BOM (LF).
- `data/sismology.parquet`: espejo columnar tipado para DuckDB y Arrow.

## Variables Clave, Reglas y Computaciones

- Variables: [id_evento](../variables/id_evento.md), [enlace_detalle](../variables/enlace_detalle.md), [enlace_detalle_legado](../variables/enlace_detalle_legado.md), [magnitud](../variables/magnitud.md), [profundidad](../variables/profundidad.md), [intensidad_mm](../variables/intensidad_mm.md), [region_base](../variables/region_base.md), [fecha_hora_registro](../variables/fecha_hora_registro.md) y [fecha_hora_utc](../variables/fecha_hora_utc.md).
- Reglas: [Regímenes Históricos](../rules/regimenes_historicos_osc.md), [Deduplicación y Filtro Espacial](../rules/deduplicacion_y_filtro_espacial.md), [Cambio de Umbrales de Profundidad 2026](../rules/cambio_umbrales_profundidad_osc_2026.md) y [Migración WordPress 2026](../rules/migracion_portal_wordpress_2026.md).[^regimenes-osc]
- Computaciones DuckDB: [Catálogo Sísmico Unificado](../computations/catalogo_sismico_unificado.md), [Cruce Preliminares vs. Validados](../computations/cruce_preliminares_vs_validados.md), [Resumen Sísmico Anual](../computations/resumen_sismico_anual.md) y [Filtro de Sismos en Bolivia](../computations/filtro_sismos_bolivia.md).

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/sismology.schema.json`.
[^osc-portal]: Observatorio San Calixto (OSC), mapa de sismicidad y fichas de detalle, https://osc.org.bo/sismicidad/.
[^regimenes-osc]: Diagnóstico empírico de regímenes y anomalías en `/rules/regimenes_historicos_osc.md`.
[^migracion-wp]: Cambios estructurales del portal WordPress 2026 en `/rules/migracion_portal_wordpress_2026.md`.
[^serie-historica]: Instantánea histórica congelada del portal Joomla en `/datasets/sismologia_bolivia_historica.md`.
