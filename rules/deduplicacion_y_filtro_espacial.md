---
type: Rule
title: "Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas"
description: "Regla analítica normativa para deduplicar por clave primaria id_evento y firma física, acotar estadísticas nacionales al bounding box de Bolivia y preservar valores nulos de profundidad."
tags:
  - rule
  - deduplicacion
  - filtro-espacial
  - sismologia
  - "TLP:CLEAR"
sources:
  - id: src-dataset
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)"
  - id: src-historica
    resource: "/datasets/sismologia_bolivia_historica.md"
    title: "Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)"
  - id: src-regimenes
    resource: "/rules/regimenes_historicos_osc.md"
    title: "Regímenes Históricos y Advertencias de Calidad del Catálogo OSC"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /datasets/sismologia_bolivia_historica.md
    - predicate: skos:related
      path: /rules/regimenes_historicos_osc.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_categorias.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_osc_2026.md
---

# Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas

Esta regla establece los criterios analíticos obligatorios para derivar conteos, resúmenes y subconjuntos confiables a partir de [Sismología de Bolivia (Catálogo Activo)](../datasets/sismologia_bolivia.md) y [Catálogo Histórico Congelado](../datasets/sismologia_bolivia_historica.md), mitigando las anomalías documentadas en [Regímenes Históricos y Advertencias de Calidad del Catálogo OSC](regimenes_historicos_osc.md).[^src-dataset][^src-historica][^src-regimenes]

## 1. Deduplicación por clave primaria (`id_evento`) y por evento sísmico físico

Existen dos niveles complementarios de deduplicación:

1. **Deduplicación por registro (`id_evento`):** En el catálogo activo `sismology`, la clave primaria entera [id_evento](../variables/id_evento.md) garantiza unicidad por ficha del portal (`4,812` filas únicas). Al integrar el histórico congelado (`4,777` filas) y el activo (`4,812` filas) mediante `FULL OUTER JOIN ON h.id_evento = a.id_evento` en [Catálogo Sísmico Unificado](../computations/catalogo_sismico_unificado.md), se obtienen exactamente **`4,814` registros únicos por `id_evento`** (`4,775` en ambos, `2` solo en histórica, `37` solo en activa).
2. **Deduplicación física de boletines republicados:** Debido a que el portal del Observatorio San Calixto ha publicado en `18` ocasiones un mismo evento físico bajo distintos parámetros `ID=` (`37` filas totales, `19` redundantes), los conteos de eventos físicos **deben** particionarse por la clave natural `(fecha_hora_registro, latitud, longitud, magnitud)` conservando el registro con mayor `id_evento` (o mayor `enlace_detalle` en `sismology_historica`):[^src-regimenes]

```sql
ROW_NUMBER() OVER (
  PARTITION BY fecha_hora_registro, latitud, longitud, magnitud
  ORDER BY id_evento DESC
) = 1
```

Esta operación reduce sin alterar los archivos crudos de Plano 0:

- `sismology_historica`: de **`4,777`** filas brutas a **`4,758`** eventos físicos deduplicados.[^src-historica]
- `sismology` activo: de **`4,812`** filas brutas a **`4,793`** eventos físicos deduplicados.[^src-dataset]
- Unión `FULL OUTER JOIN` (`4,814` registros por `id_evento`): **`4,795`** eventos físicos deduplicados (`18` grupos duplicados, `19` filas redundantes).

## 2. Filtro espacial al territorio de Bolivia

Cuando se calculen estadísticas nacionales de Bolivia (por ejemplo, conteos anuales, magnitud máxima nacional o distribución de profundidades en el país), **debe** aplicarse el filtro sobre el bounding box WGS84 declarado para Bolivia `[-69.64, -22.90, -57.45, -9.67]`:[^src-dataset][^src-regimenes]

```sql
latitud BETWEEN -22.90 AND -9.67
AND longitud BETWEEN -69.64 AND -57.45
```

Este predicado excluye los **`48`** registros ubicados fuera del recuadro geográfico boliviano (cifra idéntica en `sismology_historica`, `sismology` activo y su unión) —incluyendo grandes telesismos lejanos como Japón (`2011`), México (`2020`), Haití (`2021`) o costas de Chile y Perú— que distorsionarían métricas agregadas nacionales.[^src-regimenes] Para desgloses por división política interna, combine este filtro con la normalización de [Región Base](../variables/region_base.md) frente a [Departamentos de Bolivia](../classifications/departamentos_bolivia.md).

## 3. Tratamiento explícito de `profundidad IS NULL`

En cualquier clasificación o agregación que utilice [Profundidad](../variables/profundidad.md) y las taxonomías [Categorías de Profundidad Focal (estándar)](../classifications/profundidad_focal_categorias.md) o [OSC 2026](../classifications/profundidad_focal_osc_2026.md):[^src-regimenes]

- **Nunca** debe imputarse `profundidad IS NULL` como `0` ni clasificarse por defecto como `superficial` o `superficial_osc`.
- **Nunca** deben descartarse silenciosamente las **`309`** filas históricas (`312` en `sismology` activo) sin profundidad numérica cuando se reporten totales de eventos.
- Toda fila con `profundidad IS NULL` **debe** etiquetarse explícitamente con el código `sin_dato_numerico`, preservando su conteo separado y permitiendo su trazabilidad hacia la nota cualitativa en `observaciones`.[^src-regimenes]

## Implementación en computaciones

Esta regla se implementa directamente en las consultas DuckDB [Catálogo Sísmico Unificado](../computations/catalogo_sismico_unificado.md), [Resumen Sísmico Anual Deduplicado](../computations/resumen_sismico_anual.md) y [Filtro de Sismos en Bolivia con Clasificación de Profundidad Focal](../computations/filtro_sismos_bolivia.md).

[^src-dataset]: Catálogo activo y contrato de datos en `/datasets/sismologia_bolivia.md`.
[^src-historica]: Línea base histórica congelada (Joomla) en `/datasets/sismologia_bolivia_historica.md`.
[^src-regimenes]: Diagnóstico empírico de regímenes y anomalías en `/rules/regimenes_historicos_osc.md`.
