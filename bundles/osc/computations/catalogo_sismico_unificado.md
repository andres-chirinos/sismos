---
type: Attested Computation
title: "Catálogo Sísmico Unificado (Histórico Joomla + Activo WordPress)"
description: "Consulta DuckDB que une mediante FULL OUTER JOIN por id_evento el catálogo histórico congelado Joomla y el catálogo activo WordPress (4,814 registros únicos), combinando los mejores atributos y ambos esquemas de profundidad focal."
runtime: "duckdb"
parameters: []
tags:
  - computation
  - duckdb
  - sismologia
  - unificacion
  - "TLP:CLEAR"
sources:
  - id: src-historica
    resource: "/datasets/sismologia_bolivia_historica.md"
    title: "Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)"
  - id: src-activa
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)"
  - id: src-migracion
    resource: "/rules/migracion_portal_wordpress_2026.md"
    title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
  - id: src-umbrales
    resource: "/rules/cambio_umbrales_profundidad_osc_2026.md"
    title: "Cambio de Umbrales de Profundidad Focal del Portal OSC 2026"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
---

# Catálogo Sísmico Unificado (Histórico Joomla + Activo WordPress)

Integra mediante `FULL OUTER JOIN` sobre [id_evento](../variables/id_evento.md) las distribuciones Parquet de [Catálogo Histórico Congelado](../datasets/sismologia_bolivia_historica.md) (`4,777` filas Joomla)[^src-historica] y [Catálogo Activo WordPress](../datasets/sismologia_bolivia.md) (`4,812` filas),[^src-activa] produciendo **`4,814` registros únicos por `id_evento`**:

- **De la línea base histórica (`h`):** coordenadas históricas con mayor precisión (`latitud`, `longitud`, preservando `3–4` decimales), `responsable` (`4,772` filas), `referencias` (`1,781` filas), `enlace_detalle_legado` y los `2` eventos retirados en el portal vivo (`5537`, `5539`).
- **Del portal activo (`a`):** `intensidad_mm`, `fecha_hora_utc`, `informe_sismico_id` (`68/68` vinculados con `publicaciones_osc`), `capturado_en`, textos con tildes y `ñ` reparadas (`region_base`, `distancia_epicentral`) y los `37` registros nuevos o recuperados (`36` huecos antiguos más `ID=5605`).[^src-migracion]
- **Clasificación dual de profundidad:** Calcula directamente a partir de `profundidad` numérica tanto `categoria_profundidad_estandar` (`< 70 / 70–<300 / >= 300 km`) como `categoria_profundidad_osc_2026` (`<= 75 / <= 350 / > 350 km`), preservando `sin_dato_numerico` cuando `profundidad IS NULL`.[^src-umbrales]

*(En esta versión del bundle no se declaran `executor` ni `attester`, por lo que la consulta permanece sin atestación criptográfica para verificación automática.)*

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
    COALESCE(a.fuente, h.fuente) AS fuente,
    a.capturado_en AS capturado_en
  FROM read_parquet('data/sismology_historica.parquet') AS h
  FULL OUTER JOIN read_parquet('data/sismology.parquet') AS a
    ON h.id_evento = a.id_evento
)
SELECT
  id_evento,
  origen_registro,
  enlace_detalle,
  enlace_detalle_legado,
  magnitud,
  region_base,
  profundidad,
  CASE
    WHEN profundidad IS NULL THEN 'sin_dato_numerico'
    WHEN profundidad < 70 THEN 'superficial'
    WHEN profundidad < 300 THEN 'intermedio'
    ELSE 'profundo'
  END AS categoria_profundidad_estandar,
  CASE
    WHEN profundidad IS NULL THEN 'sin_dato_numerico'
    WHEN profundidad <= 75 THEN 'superficial_osc'
    WHEN profundidad <= 350 THEN 'intermedio_osc'
    ELSE 'profundo_osc'
  END AS categoria_profundidad_osc_2026,
  intensidad_mm,
  distancia_epicentral,
  observaciones,
  responsable,
  referencias,
  informe_sismico_id,
  latitud,
  longitud,
  fecha_hora_registro,
  fecha_hora_utc,
  fuente,
  capturado_en
FROM unido
ORDER BY fecha_hora_registro DESC, id_evento DESC;
```

[^src-historica]: Distribución Parquet `data/sismology_historica.parquet` documentada en `/datasets/sismologia_bolivia_historica.md`.
[^src-activa]: Distribución Parquet `data/sismology.parquet` documentada en `/datasets/sismologia_bolivia.md`.
[^src-migracion]: Reglas de conciliación Joomla vs. WordPress en `/rules/migracion_portal_wordpress_2026.md`.
[^src-umbrales]: Definición de ambos esquemas de profundidad focal en `/rules/cambio_umbrales_profundidad_osc_2026.md`.
