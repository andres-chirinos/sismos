---
type: Attested Computation
title: "Cruce de Detecciones Preliminares vs. Eventos Validados"
description: "Consulta DuckDB de emparejamiento espacio-temporal (ventana en segundos y distancia Haversine en kilómetros) entre detecciones automáticas preliminares (auto_bul) y eventos validados del OSC."
runtime: "duckdb"
parameters:
  - name: ventana_segundos
    type: integer
    required: false
    default: 120
    description: "Diferencia temporal absoluta máxima permitida en segundos entre fecha_hora_utc preliminar y validada."
  - name: radio_km
    type: number
    required: false
    default: 50.0
    description: "Radio epicentral máximo permitido en kilómetros (distancia Haversine WGS84 esférica R=6371 km)."
tags:
  - computation
  - duckdb
  - sismologia
  - preliminar
  - haversine
  - "TLP:CLEAR"
sources:
  - id: src-preliminar
    resource: "/datasets/sismologia_preliminar.md"
    title: "Detecciones Sísmicas Preliminares (auto_bul)"
  - id: src-activa
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)"
  - id: src-concepto
    resource: "/concepts/deteccion_sismica_preliminar.md"
    title: "Detección Sísmica Preliminar (auto_bul)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
---

# Cruce de Detecciones Preliminares vs. Eventos Validados

Empareja cada registro acumulativo de [Detecciones Sísmicas Preliminares (`auto_bul`)](../datasets/sismologia_preliminar.md) (`44` filas actuales)[^src-preliminar] con el candidato más cercano en [Sismología de Bolivia (Catálogo Activo)](../datasets/sismologia_bolivia.md)[^src-activa] dentro de una ventana temporal absoluta (`$ventana_segundos`, por defecto `120` s) y un radio epicentral Haversine (`$radio_km`, por defecto `50.0` km).

Mediante `LEFT JOIN`, la consulta **preserva explícitamente el 100% de las filas preliminares** (`estado_cruce = 'sin_coincidencia'` cuando no existe evento validado dentro de la ventana), evitando descartes silenciosos de falsas alarmas o eventos aún en revisión.[^src-concepto]

*(En esta versión del bundle no se declaran `executor` ni `attester`, por lo que la consulta permanece sin atestación criptográfica para verificación automática.)*

## Computation

```sql
WITH candidatos AS (
  SELECT
    p.id_preliminar,
    p.fecha_hora_utc AS fecha_utc_preliminar,
    p.magnitud AS magnitud_preliminar,
    p.profundidad AS profundidad_preliminar,
    p.latitud AS lat_preliminar,
    p.longitud AS lon_preliminar,
    p.region_base AS region_preliminar,
    p.estado_etiqueta,
    v.id_evento AS id_evento_validado,
    v.fecha_hora_utc AS fecha_utc_validada,
    v.magnitud AS magnitud_validada,
    v.profundidad AS profundidad_validada,
    v.latitud AS lat_validada,
    v.longitud AS lon_validada,
    v.region_base AS region_validada,
    v.intensidad_mm AS intensidad_mm_validada,
    CASE
      WHEN v.id_evento IS NOT NULL THEN
        ABS(EPOCH(CAST(v.fecha_hora_utc AS TIMESTAMP)) - EPOCH(CAST(p.fecha_hora_utc AS TIMESTAMP)))
      ELSE NULL
    END AS delta_segundos,
    CASE
      WHEN v.id_evento IS NOT NULL THEN
        2.0 * 6371.0 * ASIN(SQRT(
          LEAST(1.0,
            POWER(SIN(RADIANS(v.latitud - p.latitud) / 2.0), 2)
            + COS(RADIANS(p.latitud)) * COS(RADIANS(v.latitud))
            * POWER(SIN(RADIANS(v.longitud - p.longitud) / 2.0), 2)
          )
        ))
      ELSE NULL
    END AS distancia_km
  FROM read_parquet('data/sismology_preliminar.parquet') AS p
  LEFT JOIN read_parquet('data/sismology.parquet') AS v
    ON ABS(EPOCH(CAST(v.fecha_hora_utc AS TIMESTAMP)) - EPOCH(CAST(p.fecha_hora_utc AS TIMESTAMP))) <= $ventana_segundos
   AND (
     2.0 * 6371.0 * ASIN(SQRT(
       LEAST(1.0,
         POWER(SIN(RADIANS(v.latitud - p.latitud) / 2.0), 2)
         + COS(RADIANS(p.latitud)) * COS(RADIANS(v.latitud))
         * POWER(SIN(RADIANS(v.longitud - p.longitud) / 2.0), 2)
       )
     ))
   ) <= $radio_km
),
mejor_match AS (
  SELECT
    *,
    ROW_NUMBER() OVER (
      PARTITION BY id_preliminar
      ORDER BY delta_segundos ASC NULLS LAST, distancia_km ASC NULLS LAST, id_evento_validado DESC NULLS LAST
    ) AS rn
  FROM candidatos
)
SELECT
  id_preliminar,
  CASE
    WHEN id_evento_validado IS NOT NULL THEN 'emparejado'
    ELSE 'sin_coincidencia'
  END AS estado_cruce,
  fecha_utc_preliminar,
  magnitud_preliminar,
  profundidad_preliminar,
  lat_preliminar,
  lon_preliminar,
  region_preliminar,
  estado_etiqueta,
  id_evento_validado,
  fecha_utc_validada,
  magnitud_validada,
  profundidad_validada,
  lat_validada,
  lon_validada,
  region_validada,
  intensidad_mm_validada,
  ROUND(delta_segundos, 1) AS delta_segundos,
  ROUND(distancia_km, 2) AS distancia_km,
  ROUND(magnitud_validada - magnitud_preliminar, 2) AS delta_magnitud,
  ROUND(profundidad_validada - profundidad_preliminar, 2) AS delta_profundidad_km
FROM mejor_match
WHERE rn = 1
ORDER BY fecha_utc_preliminar DESC, id_preliminar DESC;
```

[^src-preliminar]: Distribución Parquet `data/sismology_preliminar.parquet` documentada en `/datasets/sismologia_preliminar.md`.
[^src-activa]: Distribución Parquet `data/sismology.parquet` documentada en `/datasets/sismologia_bolivia.md`.
[^src-concepto]: Definición operativa de detecciones preliminares en `/concepts/deteccion_sismica_preliminar.md`.
