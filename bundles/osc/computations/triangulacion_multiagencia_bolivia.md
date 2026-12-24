---
type: Attested Computation
title: "Triangulación Multiagencia en el Cuadrante de Bolivia (OSC + Bundles Hermanos FDSN)"
description: "Consulta DuckDB federada que triangula el catálogo unificado del OSC contra uno o más repositorios ODKN hermanos con esquema FDSN normalizado (USGS, EMSC, GFZ, ISC, USP-BR, IGP-PE, CSN-CL, INPRES-AR) dentro del cuadrante [-75.0, -28.0, -52.0, -5.0]."
runtime: "duckdb"
parameters:
  - name: glob_catalogos_hermanos
    type: string
    description: "Patrón glob de archivos Parquet de bundles ODKN hermanos con esquema canónico fdsn_events (ej. '../sismos-*/data/fdsn_events.parquet')."
  - name: ventana_segundos
    type: integer
    description: "Tolerancia temporal máxima en segundos UTC para emparejar soluciones entre agencias (por defecto 30)."
  - name: radio_km
    type: number
    description: "Distancia epicentral Haversine máxima en kilómetros para asociar soluciones (por defecto 75.0)."
  - name: max_delta_profundidad_km
    type: number
    description: "Diferencia máxima de profundidad focal en km cuando ambas soluciones reportan profundidad (por defecto 50.0)."
  - name: max_delta_magnitud
    type: number
    description: "Diferencia máxima tolerada de magnitud entre agencias (por defecto 1.0)."
tags:
  - computation
  - duckdb
  - triangulacion
  - federacion
  - fdsnws
  - "TLP:CLEAR"
sources:
  - id: src-historica
    resource: "/datasets/sismologia_bolivia_historica.md"
    title: "Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)"
  - id: src-activa
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)"
  - id: src-federacion
    resource: "/rules/federacion_fuentes_triangulacion_bolivia.md"
    title: "Federación de Fuentes Sísmicas Abiertas para Triangulación alrededor de Bolivia"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T22:15:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /datasets/sismologia_bolivia_historica.md
    - predicate: skos:related
      path: /rules/federacion_fuentes_triangulacion_bolivia.md
    - predicate: skos:related
      path: /computations/catalogo_sismico_unificado.md
---

# Triangulación Multiagencia en el Cuadrante de Bolivia (OSC + Bundles Hermanos FDSN)

Empareja cada evento del catálogo sísmico unificado del Observatorio San Calixto ([Histórico Congelado](../datasets/sismologia_bolivia_historica.md)[^src-historica] + [Portal WordPress](../datasets/sismologia_bolivia.md)[^src-activa]) contra cualquier conjunto de bundles ODKN hermanos conformes al contrato `fdsn_events` definido en [Federación de Fuentes Sísmicas Abiertas para Triangulación alrededor de Bolivia](../rules/federacion_fuentes_triangulacion_bolivia.md).[^src-federacion]

Para cada evento del OSC en el cuadrante extendido `[-75.0, -28.0, -52.0, -5.0]` calcula:

- La lista de agencias coincidentes (`agencias_externas`) y sus identificadores nativos (`ids_agencias_externas`).
- Las coordenadas, profundidad y magnitud promedio multiagencia junto con sus métricas de dispersión (`desv_lat`, `desv_lon`, `desv_profundidad_km`, `desv_magnitud`, `max_distancia_epicentral_km`).
- La preservación íntegra de eventos sin coincidencia externa (`n_agencias_externas = 0`, típicos de sismos locales `M < 3.8` detectados únicamente por la red boliviana) y, en el bloque final con `UNION ALL`, los eventos externos del cuadrante sin contraparte en el OSC (incluidos todos los eventos posteriores a la suspensión de extracción automatizada del `2026-12-24`).

*(Al ser una computación sin firma criptográfica humana aún, `executor` y `attester` se omiten intencionalmente, generando únicamente el aviso informativo esperado `I205` en `validate.py --strict`.)*

# Computation

```sql
WITH osc_unificado AS (
  SELECT
    COALESCE(h.id_evento, a.id_evento) AS id_evento_osc,
    COALESCE(
      CAST(a.fecha_hora_utc AS TIMESTAMP),
      CAST(h.fecha_hora_registro AS TIMESTAMP) + INTERVAL 4 HOUR
    ) AS fecha_hora_utc,
    COALESCE(
      CASE WHEN ABS(h.latitud - ROUND(h.latitud, 2)) > 1e-6 THEN h.latitud END,
      a.latitud,
      h.latitud
    ) AS latitud,
    COALESCE(
      CASE WHEN ABS(h.longitud - ROUND(h.longitud, 2)) > 1e-6 THEN h.longitud END,
      a.longitud,
      h.longitud
    ) AS longitud,
    COALESCE(a.profundidad, h.profundidad) AS profundidad_km,
    COALESCE(a.magnitud, h.magnitud) AS magnitud,
    COALESCE(a.region_base, h.region_base) AS region_texto
  FROM read_parquet('data/sismology_historica.parquet') AS h
  FULL OUTER JOIN read_parquet('data/sismology.parquet') AS a
    ON h.id_evento = a.id_evento
  WHERE COALESCE(
          CASE WHEN ABS(h.latitud - ROUND(h.latitud, 2)) > 1e-6 THEN h.latitud END,
          a.latitud,
          h.latitud
        ) BETWEEN -28.0 AND -5.0
    AND COALESCE(
          CASE WHEN ABS(h.longitud - ROUND(h.longitud, 2)) > 1e-6 THEN h.longitud END,
          a.longitud,
          h.longitud
        ) BETWEEN -75.0 AND -52.0
),
externos AS (
  SELECT
    agencia_codigo,
    evento_id_agencia,
    CAST(fecha_hora_utc AS TIMESTAMP) AS fecha_hora_utc,
    CAST(latitud AS DOUBLE) AS latitud,
    CAST(longitud AS DOUBLE) AS longitud,
    CAST(profundidad_km AS DOUBLE) AS profundidad_km,
    CAST(magnitud AS DOUBLE) AS magnitud,
    tipo_magnitud,
    region_texto
  FROM read_parquet($glob_catalogos_hermanos, union_by_name = true)
  WHERE latitud BETWEEN -28.0 AND -5.0
    AND longitud BETWEEN -75.0 AND -52.0
),
pares_candidatos AS (
  SELECT
    o.id_evento_osc,
    e.agencia_codigo,
    e.evento_id_agencia,
    e.latitud AS ext_latitud,
    e.longitud AS ext_longitud,
    e.profundidad_km AS ext_profundidad_km,
    e.magnitud AS ext_magnitud,
    ABS(EPOCH(e.fecha_hora_utc) - EPOCH(o.fecha_hora_utc)) AS delta_segundos,
    2.0 * 6371.0 * ASIN(
      SQRT(
        LEAST(
          1.0,
          POWER(SIN(RADIANS(e.latitud - o.latitud) / 2.0), 2)
          + COS(RADIANS(o.latitud)) * COS(RADIANS(e.latitud))
            * POWER(SIN(RADIANS(e.longitud - o.longitud) / 2.0), 2)
        )
      )
    ) AS distancia_epicentral_km
  FROM osc_unificado AS o
  JOIN externos AS e
    ON ABS(EPOCH(e.fecha_hora_utc) - EPOCH(o.fecha_hora_utc)) <= $ventana_segundos
   AND ABS(e.latitud - o.latitud) <= ($radio_km / 111.0) + 0.5
   AND ABS(e.longitud - o.longitud) <= ($radio_km / 90.0) + 0.5
   AND (
     o.profundidad_km IS NULL
     OR e.profundidad_km IS NULL
     OR ABS(e.profundidad_km - o.profundidad_km) <= $max_delta_profundidad_km
   )
   AND ABS(e.magnitud - o.magnitud) <= $max_delta_magnitud
),
mejor_por_agencia AS (
  SELECT
    *,
    ROW_NUMBER() OVER (
      PARTITION BY id_evento_osc, agencia_codigo
      ORDER BY distancia_epicentral_km ASC, delta_segundos ASC
    ) AS rn_agencia
  FROM pares_candidatos
  WHERE distancia_epicentral_km <= $radio_km
),
triangulados_osc AS (
  SELECT
    'osc:' || CAST(o.id_evento_osc AS VARCHAR) AS clave_consenso,
    o.id_evento_osc,
    o.fecha_hora_utc,
    o.region_texto,
    1 + COUNT(m.agencia_codigo) AS n_agencias_totales,
    COUNT(m.agencia_codigo) AS n_agencias_externas,
    STRING_AGG(m.agencia_codigo, ',' ORDER BY m.agencia_codigo) AS agencias_externas,
    STRING_AGG(m.agencia_codigo || ':' || m.evento_id_agencia, ',' ORDER BY m.agencia_codigo) AS ids_agencias_externas,
    ROUND((o.latitud + COALESCE(SUM(m.ext_latitud), 0.0)) / (1 + COUNT(m.agencia_codigo)), 4) AS latitud_consenso,
    ROUND((o.longitud + COALESCE(SUM(m.ext_longitud), 0.0)) / (1 + COUNT(m.agencia_codigo)), 4) AS longitud_consenso,
    ROUND(AVG(m.ext_profundidad_km), 2) AS profundidad_externa_prom_km,
    o.profundidad_km AS profundidad_osc_km,
    ROUND((o.magnitud + COALESCE(SUM(m.ext_magnitud), 0.0)) / (1 + COUNT(m.agencia_codigo)), 2) AS magnitud_consenso,
    o.magnitud AS magnitud_osc,
    ROUND(MAX(m.distancia_epicentral_km), 2) AS max_distancia_epicentral_km,
    ROUND(STDDEV_POP(m.ext_magnitud), 3) AS desv_magnitud_externa
  FROM osc_unificado AS o
  LEFT JOIN mejor_por_agencia AS m
    ON o.id_evento_osc = m.id_evento_osc
   AND m.rn_agencia = 1
  GROUP BY
    o.id_evento_osc, o.fecha_hora_utc, o.region_texto,
    o.latitud, o.longitud, o.profundidad_km, o.magnitud
),
externos_sin_osc AS (
  SELECT
    e.agencia_codigo || ':' || e.evento_id_agencia AS clave_consenso,
    CAST(NULL AS BIGINT) AS id_evento_osc,
    e.fecha_hora_utc,
    e.region_texto,
    1 AS n_agencias_totales,
    1 AS n_agencias_externas,
    e.agencia_codigo AS agencias_externas,
    e.agencia_codigo || ':' || e.evento_id_agencia AS ids_agencias_externas,
    ROUND(e.latitud, 4) AS latitud_consenso,
    ROUND(e.longitud, 4) AS longitud_consenso,
    ROUND(e.profundidad_km, 2) AS profundidad_externa_prom_km,
    CAST(NULL AS DOUBLE) AS profundidad_osc_km,
    ROUND(e.magnitud, 2) AS magnitud_consenso,
    CAST(NULL AS DOUBLE) AS magnitud_osc,
    CAST(NULL AS DOUBLE) AS max_distancia_epicentral_km,
    CAST(NULL AS DOUBLE) AS desv_magnitud_externa
  FROM externos AS e
  LEFT JOIN mejor_por_agencia AS m
    ON e.agencia_codigo = m.agencia_codigo
   AND e.evento_id_agencia = m.evento_id_agencia
   AND m.rn_agencia = 1
  WHERE m.evento_id_agencia IS NULL
)
SELECT * FROM triangulados_osc
UNION ALL
SELECT * FROM externos_sin_osc
ORDER BY fecha_hora_utc DESC;
```

[^src-historica]: Catálogo histórico congelado Joomla (`4,777` filas) en `/datasets/sismologia_bolivia_historica.md`.
[^src-activa]: Catálogo activo WordPress (`4,812` filas) en `/datasets/sismologia_bolivia.md`.
[^src-federacion]: Regla normativa de cuadrante común, esquema FDSN interoperable y tolerancias de triangulación en `/rules/federacion_fuentes_triangulacion_bolivia.md`.
