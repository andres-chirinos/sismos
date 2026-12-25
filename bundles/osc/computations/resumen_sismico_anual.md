---
type: Attested Computation
title: "Resumen Sísmico Anual Deduplicado"
description: "Consulta DuckDB sobre el catálogo unificado que agrega la sismicidad anual con deduplicación física, filtro espacial opcional a Bolivia y desglose bajo ambos esquemas de profundidad focal."
runtime: "duckdb"
parameters:
  - name: solo_bolivia
    type: boolean
    required: false
    default: true
    description: "Si es true, restringe los eventos al bounding box de Bolivia (latitud [-22.90, -9.67], longitud [-69.64, -57.45]); si es false, incluye todo el catálogo unificado."
  - name: min_magnitud
    type: number
    required: false
    default: 0.0
    description: "Umbral mínimo inclusivo de magnitud para filtrar los eventos incluidos en la agregación anual (por ejemplo 0.0 o 3.0)."
tags:
  - computation
  - duckdb
  - sismologia
  - agregacion-anual
  - "TLP:CLEAR"
sources:
  - id: src-historica
    resource: "/datasets/sismologia_bolivia_historica.md"
    title: "Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)"
  - id: src-activa
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)"
  - id: src-regla-dedup
    resource: "/rules/deduplicacion_y_filtro_espacial.md"
    title: "Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas"
  - id: src-umbrales
    resource: "/rules/cambio_umbrales_profundidad_osc_2026.md"
    title: "Cambio de Umbrales de Profundidad Focal del Portal OSC 2026"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
---

# Resumen Sísmico Anual Deduplicado

Calcula indicadores anuales de sismicidad sobre la unión `FULL OUTER JOIN` de `data/sismology_historica.parquet`[^src-historica] y `data/sismology.parquet`[^src-activa] aplicando estrictamente las normas de [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md)[^src-regla-dedup] y reportando simultáneamente el desglose bajo ambos esquemas de [Cambio de Umbrales de Profundidad Focal del Portal OSC 2026](../rules/cambio_umbrales_profundidad_osc_2026.md):[^src-umbrales]

- Deduplica eventos físicos mediante `ROW_NUMBER()` sobre `(fecha_hora_registro, latitud, longitud, magnitud)` ordenado por `id_evento DESC`.
- Permite activar o desactivar el filtro al bounding box de Bolivia mediante `$solo_bolivia` (por defecto `true`) y definir el umbral mínimo con `$min_magnitud` (por defecto `0.0`).
- Desglosa los conteos en el esquema estándar (`superficiales < 70`, `intermedios 70–<300`, `profundos >= 300`), el esquema OSC 2026 (`superficiales_osc <= 75`, `intermedios_osc <= 350`, `profundos_osc > 350`) y `sin_dato_numerico` (`profundidad IS NULL`).

*(En esta versión del bundle no se declaran `executor` ni `attester`, por lo que los resultados aún no pueden presentarse como criptográficamente atestados por un consumidor automático.)*

## Computation

```sql
WITH unido AS (
  SELECT
    COALESCE(h.id_evento, a.id_evento) AS id_evento,
    COALESCE(a.magnitud, h.magnitud) AS magnitud,
    COALESCE(h.profundidad, a.profundidad) AS profundidad,
    COALESCE(h.latitud, a.latitud) AS latitud,
    COALESCE(h.longitud, a.longitud) AS longitud,
    COALESCE(CAST(a.fecha_hora_registro AS VARCHAR), CAST(h.fecha_hora_registro AS VARCHAR)) AS fecha_hora_registro
  FROM read_parquet('data/sismology_historica.parquet') AS h
  FULL OUTER JOIN read_parquet('data/sismology.parquet') AS a
    ON h.id_evento = a.id_evento
),
deduplicados AS (
  SELECT
    id_evento,
    magnitud,
    profundidad,
    latitud,
    longitud,
    CAST(fecha_hora_registro AS TIMESTAMP) AS fecha_hora_ts,
    ROW_NUMBER() OVER (
      PARTITION BY fecha_hora_registro, latitud, longitud, magnitud
      ORDER BY id_evento DESC
    ) AS rn
  FROM unido
),
filtrados AS (
  SELECT
    CAST(EXTRACT(YEAR FROM fecha_hora_ts) AS INTEGER) AS anio,
    magnitud,
    profundidad
  FROM deduplicados
  WHERE rn = 1
    AND magnitud >= $min_magnitud
    AND (
      NOT $solo_bolivia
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
  COUNT(*) FILTER (WHERE profundidad IS NOT NULL AND profundidad <= 75) AS superficiales_osc,
  COUNT(*) FILTER (WHERE profundidad IS NOT NULL AND profundidad > 75 AND profundidad <= 350) AS intermedios_osc,
  COUNT(*) FILTER (WHERE profundidad IS NOT NULL AND profundidad > 350) AS profundos_osc,
  COUNT(*) FILTER (WHERE profundidad IS NULL) AS sin_dato_numerico
FROM filtrados
GROUP BY anio
ORDER BY anio DESC;
```

[^src-historica]: Distribución Parquet `data/sismology_historica.parquet` documentada en `/datasets/sismologia_bolivia_historica.md`.
[^src-activa]: Distribución Parquet `data/sismology.parquet` documentada en `/datasets/sismologia_bolivia.md`.
[^src-regla-dedup]: Regla normativa de deduplicación, filtro espacial y profundidad nula en `/rules/deduplicacion_y_filtro_espacial.md`.
[^src-umbrales]: Regla de comparación entre umbrales estándar y OSC 2026 en `/rules/cambio_umbrales_profundidad_osc_2026.md`.
