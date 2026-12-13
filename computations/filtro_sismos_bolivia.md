---
type: Attested Computation
title: "Filtro de Sismos en Bolivia con Clasificación de Profundidad Focal"
description: "Consulta DuckDB que filtra y deduplica eventos dentro del bounding box de Bolivia enlazando cada sismo con la clasificación de profundidad focal."
runtime: "duckdb"
parameters:
  - name: min_magnitud
    type: number
    required: false
    description: "Umbral mínimo inclusivo de magnitud para filtrar los sismos en Bolivia (por ejemplo 3.0 o 4.0)."
  - name: anio_inicio
    type: integer
    required: false
    description: "Año calendario inicial inclusivo a partir del cual se seleccionan los eventos (por ejemplo 2009 o 2016)."
tags:
  - computation
  - duckdb
  - sismologia
  - clasificacion
  - "TLP:CLEAR"
sources:
  - id: src-dataset
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Histórico del Observatorio San Calixto"
  - id: src-clasificacion-profundidad
    resource: "/classifications/profundidad_focal_categorias.md"
    title: "Categorías de Profundidad Focal"
  - id: src-regla-dedup
    resource: "/rules/deduplicacion_y_filtro_espacial.md"
    title: "Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
---

# Filtro de Sismos en Bolivia con Clasificación de Profundidad Focal

Extrae el listado de eventos sísmicos físicos deduplicados dentro del bounding box de Bolivia a partir de `data/sismology.parquet` de [Sismología de Bolivia](../datasets/sismologia_bolivia.md)[^src-dataset], aplicando [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md)[^src-regla-dedup] y enriqueciendo cada fila mediante `LEFT JOIN` con la tabla controlada `classifications/profundidad_focal_categorias.csv` de [Categorías de Profundidad Focal](../classifications/profundidad_focal_categorias.md).[^src-clasificacion-profundidad]

Los registros históricos con `profundidad IS NULL` reciben explícitamente el código `sin_dato_numerico` sin perderse en el cruce, y los parámetros `:min_magnitud` y `:anio_inicio` permiten acotar severidad y ventana temporal (por ejemplo, `:anio_inicio = 2016` para análisis homogéneos posteriores al salto de cobertura).

*(En esta versión inicial del bundle no se declaran `executor` ni `attester`, por lo que los resultados aún no pueden presentarse como criptográficamente atestados por un consumidor automático.)*

# Computation

```sql
WITH deduplicados AS (
  SELECT
    enlace_detalle,
    magnitud,
    region_base,
    profundidad,
    distancia_epicentral,
    observaciones,
    responsable,
    referencias,
    latitud,
    longitud,
    fecha_hora_registro,
    CAST(fecha_hora_registro AS TIMESTAMP) AS fecha_hora_ts,
    fuente,
    ROW_NUMBER() OVER (
      PARTITION BY fecha_hora_registro, latitud, longitud, magnitud
      ORDER BY enlace_detalle DESC
    ) AS rn
  FROM read_parquet('data/sismology.parquet')
),
clasificados AS (
  SELECT
    d.enlace_detalle,
    d.fecha_hora_registro,
    CAST(EXTRACT(YEAR FROM d.fecha_hora_ts) AS INTEGER) AS anio,
    d.magnitud,
    d.profundidad,
    CASE
      WHEN d.profundidad IS NULL THEN 'sin_dato_numerico'
      WHEN d.profundidad < 70 THEN 'superficial'
      WHEN d.profundidad < 300 THEN 'intermedio'
      ELSE 'profundo'
    END AS categoria_profundidad_codigo,
    d.region_base,
    d.latitud,
    d.longitud,
    d.distancia_epicentral,
    d.observaciones,
    d.responsable,
    d.referencias,
    d.fuente
  FROM deduplicados AS d
  WHERE d.rn = 1
    AND d.latitud BETWEEN -22.90 AND -9.67
    AND d.longitud BETWEEN -69.64 AND -57.45
    AND d.magnitud >= :min_magnitud
    AND CAST(EXTRACT(YEAR FROM d.fecha_hora_ts) AS INTEGER) >= :anio_inicio
)
SELECT
  c.enlace_detalle,
  c.fecha_hora_registro,
  c.anio,
  c.magnitud,
  c.profundidad,
  c.categoria_profundidad_codigo,
  COALESCE(cat.label, 'Sin dato numérico de profundidad') AS categoria_profundidad_etiqueta,
  c.region_base,
  c.latitud,
  c.longitud,
  c.distancia_epicentral,
  c.observaciones,
  c.responsable,
  c.referencias,
  c.fuente
FROM clasificados AS c
LEFT JOIN read_csv_auto('classifications/profundidad_focal_categorias.csv') AS cat
  ON c.categoria_profundidad_codigo = cat.code
ORDER BY c.fecha_hora_registro DESC;
```

[^src-dataset]: Distribución Parquet `data/sismology.parquet` documentada en `/datasets/sismologia_bolivia.md`.
[^src-clasificacion-profundidad]: Tabla de códigos `classifications/profundidad_focal_categorias.csv` documentada en `/classifications/profundidad_focal_categorias.md`.
[^src-regla-dedup]: Regla normativa de deduplicación, filtro espacial y profundidad nula en `/rules/deduplicacion_y_filtro_espacial.md`.
