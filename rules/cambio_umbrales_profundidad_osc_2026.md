---
type: Rule
title: "Cambio de Umbrales de Profundidad Focal del Portal OSC 2026"
description: "Regla documental que registra la transición entre la estratificación estándar (<70 / 70–<300 / >=300 km) y la leyenda del portal WordPress OSC 2026 (0–75 / 75–350 / >350 km), incluyendo pesos geométricos de referencia y advertencias estadísticas."
tags:
  - "TLP:CLEAR"
  - regla
  - profundidad
  - osc-2026
sources:
  - id: osc-sismicidad
    resource: "https://osc.org.bo/sismicidad/"
    title: "Observatorio San Calixto — Mapa de Sismicidad (leyenda y slider 0–700 km, WordPress 2026)"
  - id: usgs-focal-depth
    resource: "https://earthquake.usgs.gov/learn/glossary/?term=focal%20depth"
    title: "USGS Earthquake Glossary: Focal depth"
  - id: clf-estandar
    resource: "/classifications/profundidad_focal_categorias.md"
    title: "Categorías de Profundidad Focal (estándar <70 / 70–<300 / >=300 km)"
  - id: clf-osc-2026
    resource: "/classifications/profundidad_focal_osc_2026.md"
    title: "Categorías de Profundidad Focal — Portal OSC 2026 (0–75 / 75–350 / >350 km)"
  - id: cw-profundidad
    resource: "/crosswalks/profundidad_70_300_a_osc_75_350.md"
    title: "Crosswalk de Profundidad Focal: 70/300 km a OSC 75/350 km"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T19:00:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /classifications/profundidad_focal_categorias.md
    - predicate: skos:related
      path: /classifications/profundidad_focal_osc_2026.md
    - predicate: skos:related
      path: /crosswalks/profundidad_70_300_a_osc_75_350.md
    - predicate: skos:related
      path: /concepts/profundidad_focal.md
    - predicate: skos:related
      path: /variables/profundidad.md
---

# Cambio de Umbrales de Profundidad Focal del Portal OSC 2026

El 16 de diciembre de 2026, tras la migración del portal del Observatorio San Calixto (OSC) a WordPress, la visualización interactiva de sismicidad (`/sismicidad/`) adoptó nuevos cortes de profundidad focal distintos a la convención sismológica histórica (`< 70 / 70–<300 / >= 300 km`) utilizada previamente en este paquete.[^osc-sismicidad][^usgs-focal-depth]

Esta regla preserva ambos esquemas sin sobrescribir la clasificación histórica verificada y documenta la correspondencia formal implementada en el crosswalk [Crosswalk de Profundidad Focal: 70/300 km a OSC 75/350 km](../crosswalks/profundidad_70_300_a_osc_75_350.md).[^clf-estandar][^clf-osc-2026][^cw-profundidad]

## 1. Comparación de esquemas de estratificación

La leyenda textual publicada en `/sismicidad/` muestra `Superficial (0 - 75 km)`, `Intermedio (75 - 350 km)` y `Profundo (> 350 km)`. La función JavaScript operativa `getColorProfundidad(prof)` desambigua los límites exactos como `<= 75`, `<= 350` y `> 350` sobre el dominio del selector deslizante `#prof-min`/`#prof-max` (`0` a `700 km`).[^osc-sismicidad]

| Categoría | Estándar histórico ([profundidad_focal_categorias](../classifications/profundidad_focal_categorias.md)) | Portal WordPress OSC 2026 ([profundidad_focal_osc_2026](../classifications/profundidad_focal_osc_2026.md)) | Color y condición JS en `/sismicidad/` |
| :--- | :--- | :--- | :--- |
| Superficial | `superficial`: `[0, 70)` km | `superficial_osc`: `[0, 75]` km | `#72979f` (`prof <= 75`) |
| Intermedio | `intermedio`: `[70, 300)` km | `intermedio_osc`: `(75, 350]` km | `#02314b` (`75 < prof <= 350`) |
| Profundo | `profundo`: `[300, 700]` km (y `>= 300` km general) | `profundo_osc`: `(350, 700]` km | `#721514` (`prof > 350`) |

## 2. Pesos geométricos uniformes de solapamiento sobre `[0, 700]` km

Para documentar la transición categórica en ausencia de profundidad numérica, el crosswalk aplica **pesos de solapamiento geométrico uniforme** calculados como la fracción de longitud del intervalo origen dentro de cada intervalo destino sobre el dominio acotado `[0, 700]` km del portal OSC (`valid_from: 2026-12-16`):[^cw-profundidad][^osc-sismicidad]

| Código origen | Código destino | Cardinalidad | Solapamiento (km) | Fracción exacta | Peso (`weight`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `superficial` | `superficial_osc` | `N:1` | `[0, 70)` | `70 / 70` (contenido total) | *(sin peso; `N:1`)* |
| `intermedio` | `superficial_osc` | `1:N` | `[70, 75]` | `5 / 230` | `0.021739` |
| `intermedio` | `intermedio_osc` | `1:N` | `(75, 300)` | `225 / 230` | `0.978261` |
| `profundo` | `intermedio_osc` | `1:N` | `[300, 350]` | `50 / 400` | `0.125000` |
| `profundo` | `profundo_osc` | `1:N` | `(350, 700]` | `350 / 400` | `0.875000` |

Comprobación de conservación (`Decimal`, tolerancia `1e-6`):

- `intermedio`: `0.021739 + 0.978261 = 1.000000`.
- `profundo`: `0.125000 + 0.875000 = 1.000000`.

## 3. Advertencia estadística obligatoria

1. **Puente geométrico de referencia, no conteo empírico:** Los pesos `1:N` anteriores reflejan únicamente el solapamiento lineal uniforme sobre el dominio `[0, 700]` km. **No representan** proporciones empíricas de eventos sísmicos en Bolivia (donde la sismicidad de subducción no se distribuye uniformemente con la profundidad).
2. **Prohibido aplicar pesos a medidas no aditivas:** Estos pesos **jamás** deben aplicarse a tasas, medianas, porcentajes, promedios de magnitud ni recategorizaciones cualitativas individuales.
3. **Reclasificación directa obligatoria cuando exista dato numérico:** Siempre que el registro disponga del valor numérico [Profundidad (`profundidad`)](../variables/profundidad.md) en kilómetros, el analista debe reclasificar directamente cada evento aplicando los umbrales exactos (`< 70 / 70–<300 / >= 300 km` o `<= 75 / <= 350 / > 350 km`), sin recurrir al crosswalk categórico.
4. **Preservación de nulos históricos (`2009–2015`):** Los registros sin profundidad numérica conservan el código explícito `sin_dato_numerico` conforme a [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](deduplicacion_y_filtro_espacial.md).

[^osc-sismicidad]: Observatorio San Calixto (OSC), mapa interactivo de sismicidad y leyenda de profundidades (`0–700 km`), https://osc.org.bo/sismicidad/.
[^usgs-focal-depth]: U.S. Geological Survey (USGS) Earthquake Glossary — Focal depth, https://earthquake.usgs.gov/learn/glossary/?term=focal%20depth.
[^clf-estandar]: Clasificación estándar histórica (`/classifications/profundidad_focal_categorias.md`).
[^clf-osc-2026]: Clasificación del portal WordPress OSC 2026 (`/classifications/profundidad_focal_osc_2026.md`).
[^cw-profundidad]: Tabla de correspondencia direccional (`/crosswalks/profundidad_70_300_a_osc_75_350.md`).
