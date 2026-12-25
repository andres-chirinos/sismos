---
type: Attested Computation
title: "Filtro de Sismos en Bolivia con Clasificación de Profundidad Focal"
description: "Consulta DuckDB sobre el catálogo unificado que filtra y deduplica eventos dentro del bounding box de Bolivia enlazando cada sismo con ambas clasificaciones de profundidad focal."
runtime: "duckdb"
parameters:
  - name: min_magnitud
    type: number
    required: false
    default: 0.0
    description: "Umbral mínimo inclusivo de magnitud para filtrar los sismos en Bolivia (por ejemplo 0.0, 3.0 o 4.0)."
  - name: anio_inicio
    type: integer
    required: false
    default: 2009
    description: "Año calendario inicial inclusivo a partir del cual se seleccionan los eventos (por ejemplo 2009 o 2016)."
tags:
  - computation
  - duckdb
  - sismologia
  - clasificacion
  - "TLP:CLEAR"
sources:
  - id: src-historica
    resource: "/datasets/sismologia_bolivia_historica.md"
    title: "Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)"
  - id: src-activa
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)"
  - id: src-clasificacion-profundidad
    resource: "/classifications/profundidad_focal_categorias.md"
    title: "Categorías de Profundidad Focal"
  - id: src-clasificacion-osc
    resource: "/classifications/profundidad_focal_osc_2026.md"
    title: "Categorías de Profundidad Focal — OSC 2026"
  - id: src-regla-dedup
    resource: "/rules/deduplicacion_y_filtro_espacial.md"
    title: "Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
---

# Filtro de Sismos en Bolivia con Clasificación de Profundidad Focal

Extrae el listado de eventos sísmicos físicos deduplicados dentro del bounding box de Bolivia a partir de la unión `FULL OUTER JOIN` entre `data/sismology_historica.parquet`[^src-historica] y `data/sismology.parquet`,[^src-activa] aplicando [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md)[^src-regla-dedup] y enriqueciendo cada fila mediante `LEFT JOIN` con **ambas** tablas controladas: [Categorías de Profundidad Focal (estándar)](../classifications/profundidad_focal_categorias.md)[^src-clasificacion-profundidad] y [Categorías de Profundidad Focal — OSC 2026](../classifications/profundidad_focal_osc_2026.md).[^src-clasificacion-osc]

Los registros históricos con `profundidad IS NULL` reciben explícitamente el código `sin_dato_numerico` en ambos esquemas sin perderse en el cruce. Los parámetros `$min_magnitud` (por defecto `0.0`) y `$anio_inicio` (por defecto `2009`) permiten acotar severidad y ventana temporal (por ejemplo, `$anio_inicio = 2016` para series homogéneas).

*(En esta versión del bundle no se declaran `executor` ni `attester`, por lo que los resultados aún no pueden presentarse como criptográficamente atestados por un consumidor automático.)*

## Computation

```sql
WITH unido AS (
  SELECT
    COALESCE(h.id_evento, a.id_evento) AS id_evento,
    CASE
      WHEN h.id_evento IS NOT NULL AND a.id_evento IS NOT NULL THEN 'ambos'
      WHEN h.id_evento IS NOT NULL THEN 'solo_historica'
      ELSE 'solo_activa'
    END AS origen_registro,
    COALESCE(a.enlace_detalle, h.enlace_detalle) AS enlace_detalle,
    COALESCE(h.enlace_detalle_legado, a.enlace_detalle_legado) AS enlace_detalle_legado,
    COALESCE(a.magnitud, h.magnitud) AS magnitud,
    COALESCE(a.region_base, h.region_base) AS region_base,
    COALESCE(h.profundidad, a.profundidad) AS profundidad,
    a.intensidad_mm AS intensidad_mm,
    COALESCE(a.distancia_epicentral, h.distancia_epicentral) AS distancia_epicentral,
    COALESCE(a.observaciones, h.observaciones) AS observaciones,
    h.responsable AS responsable,
    h.referencias AS referencias,
    a.informe_sismico_id AS informe_sismico_id,
    COALESCE(h.latitud, a.latitud) AS latitud,
    COALESCE(h.longitud, a.longitud) AS longitud,
    COALESCE(CAST(a.fecha_hora_registro AS VARCHAR), CAST(h.fecha_hora_registro AS VARCHAR)) AS fecha_hora_registro,
    a.fecha_hora_utc AS fecha_hora_utc,
    COALESCE(a.fuente, h.fuente) AS fuente
  FROM read_parquet('data/sismology_historica.parquet') AS h
  FULL OUTER JOIN read_parquet('data/sismology.parquet') AS a
    ON h.id_evento = a.id_evento
),
deduplicados AS (
  SELECT
    *,
    CAST(fecha_hora_registro AS TIMESTAMP) AS fecha_hora_ts,
    ROW_NUMBER() OVER (
      PARTITION BY fecha_hora_registro, latitud, longitud, magnitud
      ORDER BY id_evento DESC
    ) AS rn
  FROM unido
),
clasificados AS (
  SELECT
    d.*,
    CAST(EXTRACT(YEAR FROM d.fecha_hora_ts) AS INTEGER) AS anio,
    CASE
      WHEN d.profundidad IS NULL THEN 'sin_dato_numerico'
      WHEN d.profundidad < 70 THEN 'superficial'
      WHEN d.profundidad < 300 THEN 'intermedio'
      ELSE 'profundo'
    END AS categoria_profundidad_codigo,
    CASE
      WHEN d.profundidad IS NULL THEN 'sin_dato_numerico'
      WHEN d.profundidad <= 75 THEN 'superficial_osc'
      WHEN d.profundidad <= 350 THEN 'intermedio_osc'
      ELSE 'profundo_osc'
    END AS categoria_profundidad_osc_codigo
  FROM deduplicados AS d
  WHERE d.rn = 1
    AND d.latitud BETWEEN -22.90 AND -9.67
    AND d.longitud BETWEEN -69.64 AND -57.45
    AND d.magnitud >= $min_magnitud
    AND CAST(EXTRACT(YEAR FROM d.fecha_hora_ts) AS INTEGER) >= $anio_inicio
)
SELECT
  c.id_evento,
  c.origen_registro,
  c.enlace_detalle,
  c.enlace_detalle_legado,
  c.fecha_hora_registro,
  c.fecha_hora_utc,
  c.anio,
  c.magnitud,
  c.profundidad,
  c.intensidad_mm,
  c.categoria_profundidad_codigo,
  COALESCE(cat.label, 'Sin dato numérico de profundidad') AS categoria_profundidad_etiqueta,
  c.categoria_profundidad_osc_codigo,
  COALESCE(cat_osc.label, 'Sin dato numérico de profundidad') AS categoria_profundidad_osc_etiqueta,
  c.region_base,
  c.latitud,
  c.longitud,
  c.distancia_epicentral,
  c.observaciones,
  c.responsable,
  c.referencias,
  c.informe_sismico_id,
  c.fuente
FROM clasificados AS c
LEFT JOIN read_csv_auto('classifications/profundidad_focal_categorias.csv') AS cat
  ON c.categoria_profundidad_codigo = cat.code
LEFT JOIN read_csv_auto('classifications/profundidad_focal_osc_2026.csv') AS cat_osc
  ON c.categoria_profundidad_osc_codigo = cat_osc.code
ORDER BY c.fecha_hora_registro DESC, c.id_evento DESC;
```

[^src-historica]: Distribución Parquet `data/sismology_historica.parquet` documentada en `/datasets/sismologia_bolivia_historica.md`.
[^src-activa]: Distribución Parquet `data/sismology.parquet` documentada en `/datasets/sismologia_bolivia.md`.
[^src-clasificacion-profundidad]: Tabla de códigos `classifications/profundidad_focal_categorias.csv` documentada en `/classifications/profundidad_focal_categorias.md`.
[^src-clasificacion-osc]: Tabla de códigos `classifications/profundidad_focal_osc_2026.csv` documentada en `/classifications/profundidad_focal_osc_2026.md`.
[^src-regla-dedup]: Regla normativa de deduplicación, filtro espacial y profundidad nula en `/rules/deduplicacion_y_filtro_espacial.md`.
