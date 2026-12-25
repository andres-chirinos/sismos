---
type: Attested Computation
title: "Resumen de Triangulación y Cobertura Multiagencia"
description: "Consulta DuckDB reproducible sobre sismos_consolidado.parquet que cuantifica por año los eventos físicos únicos, el porcentaje triangulado por >=2 agencias, la dispersión epicentral y los eventos dentro del recuadro de Bolivia."
runtime: "duckdb"
parameters:
  - name: solo_bolivia
    type: boolean
    description: "Si es true, restringe el resumen al recuadro nacional de Bolivia [-69.64, -22.90, -57.45, -9.67]."
  - name: min_magnitud
    type: number
    description: "Magnitud preferida mínima inclusiva a incluir en el resumen (ej. 3.0)."
tags:
  - computation
  - duckdb
  - triangulacion
  - consolidado
  - "TLP:CLEAR"
sources:
  - id: src-consolidado
    resource: "/datasets/sismos_consolidado.md"
    title: "Catálogo Sísmico Consolidado Multiagencia — Cuadrante de Bolivia"
  - id: src-regla
    resource: "/rules/metodologia_consolidacion_y_atribucion.md"
    title: "Metodología de Consolidación, Deduplicación y Atribución Multiagencia"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T23:42:32Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismos_consolidado.md
    - predicate: skos:related
      path: /rules/metodologia_consolidacion_y_atribucion.md
---

# Resumen de Triangulación y Cobertura Multiagencia

Resume anualmente el [Catálogo Sísmico Consolidado Multiagencia](../datasets/sismos_consolidado.md)[^src-consolidado] conforme a [Metodología de Consolidación, Deduplicación y Atribución Multiagencia](../rules/metodologia_consolidacion_y_atribucion.md).[^src-regla]

*(Al ser una computación sin firma criptográfica humana aún, `executor` y `attester` se omiten intencionalmente, generando únicamente el aviso informativo esperado `I205` en `validate.py --strict`.)*

# Computation

```sql
SELECT
  EXTRACT(YEAR FROM CAST(fecha_hora_utc AS TIMESTAMP))::INTEGER AS anio_utc,
  COUNT(*) AS eventos_fisicos_unicos,
  COUNT(*) FILTER (WHERE n_fuentes >= 2) AS eventos_triangulados_2plus,
  COUNT(*) FILTER (WHERE n_fuentes >= 3) AS eventos_triangulados_3plus,
  COUNT(*) FILTER (WHERE mw_gcmt IS NOT NULL) AS eventos_con_tensor_gcmt,
  ROUND(AVG(n_fuentes), 2) AS promedio_fuentes,
  ROUND(AVG(max_distancia_epicentral_km), 2) AS dist_max_prom_km,
  ROUND(MAX(magnitud_preferida), 2) AS magnitud_maxima
FROM read_parquet('data/sismos_consolidado.parquet')
WHERE (NOT $solo_bolivia OR en_bolivia_bbox)
  AND (magnitud_preferida IS NULL OR magnitud_preferida >= $min_magnitud)
GROUP BY 1
ORDER BY 1 DESC;
```

[^src-consolidado]: Catálogo maestro deduplicado en `/datasets/sismos_consolidado.md`.
[^src-regla]: Regla metodológica en `/rules/metodologia_consolidacion_y_atribucion.md`.
