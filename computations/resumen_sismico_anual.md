---
type: Attested Computation
title: "Resumen Sísmico Anual Deduplicado"
description: "Consulta DuckDB que agrega la sismicidad anual con deduplicación física, filtro espacial opcional a Bolivia y desglose por categoría de profundidad focal."
runtime: "duckdb"
parameters:
  - name: solo_bolivia
    type: boolean
    required: false
    description: "Si es true, restringe los eventos al bounding box de Bolivia (latitud [-22.90, -9.67], longitud [-69.64, -57.45]); si es false, incluye todo el catálogo OSC."
  - name: min_magnitud
    type: number
    required: false
    description: "Umbral mínimo inclusivo de magnitud para filtrar los eventos incluidos en la agregación anual (por ejemplo 0.0 o 3.0)."
tags:
  - computation
  - duckdb
  - sismologia
  - agregacion-anual
  - "TLP:CLEAR"
sources:
  - id: src-dataset
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Histórico del Observatorio San Calixto"
  - id: src-regla-dedup
    resource: "/rules/deduplicacion_y_filtro_espacial.md"
    title: "Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
---

# Resumen Sísmico Anual Deduplicado

Calcula indicadores anuales de sismicidad a partir de `data/sismology.parquet` de [Sismología de Bolivia](../datasets/sismologia_bolivia.md)[^src-dataset] aplicando estrictamente las normas definidas en [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md):[^src-regla-dedup]

- Deduplica eventos físicos mediante `ROW_NUMBER()` sobre `(fecha_hora_registro, latitud, longitud, magnitud)` ordenado por `enlace_detalle DESC`.
- Convierte [Fecha y Hora de Registro](../variables/fecha_hora_registro.md) a marca temporal (`CAST(fecha_hora_registro AS TIMESTAMP)`) para extraer el año calendario.
- Permite activar o desactivar el filtro al bounding box de Bolivia mediante `:solo_bolivia` y establecer un umbral mínimo con `:min_magnitud`.
- Desglosa los conteos en `superficiales` (`< 70 km`), `intermedios` (`70` a `< 300 km`), `profundos` (`>= 300 km`) y `sin_dato_numerico` (`profundidad IS NULL`), sin descartar la era cualitativa `2009–2015`.

*(En esta versión inicial del bundle no se declaran `executor` ni `attester`, por lo que los resultados aún no pueden presentarse como criptográficamente atestados por un consumidor automático.)*

# Computation

```sql
WITH deduplicados AS (
  SELECT
    enlace_detalle,
    magnitud,
    profundidad,
    latitud,
    longitud,
    CAST(fecha_hora_registro AS TIMESTAMP) AS fecha_hora_ts,
    ROW_NUMBER() OVER (
      PARTITION BY fecha_hora_registro, latitud, longitud, magnitud
      ORDER BY enlace_detalle DESC
    ) AS rn
  FROM read_parquet('data/sismology.parquet')
),
filtrados AS (
  SELECT
    CAST(EXTRACT(YEAR FROM fecha_hora_ts) AS INTEGER) AS anio,
    magnitud,
    profundidad
  FROM deduplicados
  WHERE rn = 1
    AND magnitud >= :min_magnitud
    AND (
      NOT :solo_bolivia
      OR (
        latitud BETWEEN -22.90 AND -9.67
        AND longitud BETWEEN -69.64 AND -57.45
      )
    )
)
SELECT
  anio,
  COUNT(*) AS total_eventos,
  ROUND(MIN(magnitud), 2) AS magnitud_min,
  ROUND(AVG(magnitud), 2) AS magnitud_promedio,
  ROUND(MAX(magnitud), 2) AS magnitud_max,
  ROUND(AVG(profundidad), 2) AS profundidad_promedio_km,
  COUNT(*) FILTER (WHERE profundidad IS NOT NULL AND profundidad < 70) AS superficiales,
  COUNT(*) FILTER (WHERE profundidad IS NOT NULL AND profundidad >= 70 AND profundidad < 300) AS intermedios,
  COUNT(*) FILTER (WHERE profundidad IS NOT NULL AND profundidad >= 300) AS profundos,
  COUNT(*) FILTER (WHERE profundidad IS NULL) AS sin_dato_numerico
FROM filtrados
GROUP BY anio
ORDER BY anio DESC;
```

[^src-dataset]: Distribución Parquet `data/sismology.parquet` documentada en `/datasets/sismologia_bolivia.md`.
[^src-regla-dedup]: Regla normativa de deduplicación, filtro espacial y profundidad nula en `/rules/deduplicacion_y_filtro_espacial.md`.
