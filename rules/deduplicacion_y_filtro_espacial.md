---
type: Rule
title: "Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas"
description: "Regla analítica normativa para deduplicar eventos sísmicos físicos, acotar estadísticas nacionales al bounding box de Bolivia y preservar valores nulos de profundidad."
tags:
  - rule
  - deduplicacion
  - filtro-espacial
  - sismologia
  - "TLP:CLEAR"
sources:
  - id: src-dataset
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Histórico del Observatorio San Calixto"
  - id: src-regimenes
    resource: "/rules/regimenes_historicos_osc.md"
    title: "Regímenes Históricos y Advertencias de Calidad del Catálogo OSC"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /rules/regimenes_historicos_osc.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_categorias.md
---

# Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas

Esta regla establece los criterios analíticos obligatorios para derivar conteos, resúmenes y subconjuntos confiables a partir de [Sismología de Bolivia](../datasets/sismologia_bolivia.md), mitigando las anomalías documentadas en [Regímenes Históricos y Advertencias de Calidad del Catálogo OSC](regimenes_historicos_osc.md).[^src-dataset][^src-regimenes]

## 1. Deduplicación de eventos sísmicos físicos

Debido a que el portal del Observatorio San Calixto ha publicado en `18` ocasiones un mismo evento bajo múltiples URLs en [Enlace de Detalle](../variables/enlace_detalle.md) (`37` filas totales), la deduplicación física **debe** particionarse por la clave natural `(fecha_hora_registro, latitud, longitud, magnitud)` conservando el registro con mayor `enlace_detalle` (boletín más reciente):[^src-regimenes]

```sql
ROW_NUMBER() OVER (
  PARTITION BY fecha_hora_registro, latitud, longitud, magnitud
  ORDER BY enlace_detalle DESC
) = 1
```

Esta operación reduce las `4,764` filas brutas del catálogo a `4,745` eventos físicos deduplicados sin alterar el archivo crudo de Plano 0.[^src-dataset]

## 2. Filtro espacial al territorio de Bolivia

Cuando se calculen estadísticas nacionales de Bolivia (por ejemplo, conteos anuales, magnitud máxima nacional o distribución de profundidades en el país), **debe** aplicarse el filtro sobre el bounding box WGS84 declarado para Bolivia `[-69.64, -22.90, -57.45, -9.67]`:[^src-dataset][^src-regimenes]

```sql
latitud BETWEEN -22.90 AND -9.67
AND longitud BETWEEN -69.64 AND -57.45
```

Este predicado excluye los `48` registros ubicados fuera del recuadro geográfico boliviano —incluyendo grandes telesismos lejanos como Japón (`2011`), México (`2020`), Haití (`2021`) o costas de Chile y Perú— que distorsionarían métricas agregadas nacionales.[^src-regimenes] Para desgloses por división política interna, combine este filtro con la normalización de [Región Base](../variables/region_base.md) frente a [Departamentos de Bolivia](../classifications/departamentos_bolivia.md).

## 3. Tratamiento explícito de `profundidad IS NULL`

En cualquier clasificación o agregación que utilice [Profundidad](../variables/profundidad.md) y la taxonomía [Categorías de Profundidad Focal](../classifications/profundidad_focal_categorias.md):[^src-regimenes]

- **Nunca** debe imputarse `profundidad IS NULL` como `0` ni clasificarse por defecto como `superficial`.
- **Nunca** deben descartarse silenciosamente las `309` filas de la era `2009–2015` cuando se reporten totales históricos de eventos.
- Toda fila con `profundidad IS NULL` **debe** etiquetarse explícitamente con el código `sin_dato_numerico`, preservando su conteo separado y permitiendo su trazabilidad hacia la nota cualitativa en `observaciones`.[^src-regimenes]

## Implementación en computaciones

Esta regla se implementa directamente en las consultas DuckDB [Resumen Sísmico Anual Deduplicado](../computations/resumen_sismico_anual.md) y [Filtro de Sismos en Bolivia con Clasificación de Profundidad Focal](../computations/filtro_sismos_bolivia.md).

[^src-dataset]: Catálogo histórico y contrato de datos en `/datasets/sismologia_bolivia.md`.
[^src-regimenes]: Diagnóstico empírico de regímenes y anomalías en `/rules/regimenes_historicos_osc.md`.
