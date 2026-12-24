---
type: Variable
title: "Intensidad Mercalli Modificada (`intensidad_mm`)"
description: "Texto de intensidad macrosísmica en la escala de Mercalli Modificada incorporado en el portal WordPress OSC 2026, con advertencia de formato ucwords."
resource: "/data/datapackage.yaml#sismology/intensidad_mm"
tags:
  - variable
  - sismologia
  - intensidad
  - mercalli
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: migracion-wp
    resource: "/rules/migracion_portal_wordpress_2026.md"
    title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /concepts/intensidad_mercalli.md
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /datasets/sismologia_preliminar.md
---

# Intensidad Mercalli Modificada (`intensidad_mm`)

Recoge literalmente el valor publicado bajo `Intensidad (MM)` en el portal WordPress del OSC para eventos validados ([Sismología de Bolivia](../datasets/sismologia_bolivia.md)) y preliminares ([Detecciones Preliminares](../datasets/sismologia_preliminar.md)), relacionado con el concepto [Intensidad de Mercalli Modificada (MM)](../concepts/intensidad_mercalli.md).[^contrato-dp]

Su definición física reside en [sismology.schema.json](../data/sismology.schema.json).[^contrato-dp]

## Advertencias de Calidad Textual

- **Transformación `ucwords` en origen:** El portal WordPress aplica capitalización tipo título a los números romanos y siglas, produciendo variantes heterogéneas como `'No procesada'` (`4,409` filas), `'Intensidad I'` (`151`), `'Mm'` (`84`), `'I M.M.'` (`24`), `'Intensidad I M.M.'` (`21`), `'Intensidad I.'` (`10`), `'Intensidad Iii'` (`10`), `'I-Ii M.M.'` (`10`), `'Ii-Iii Mm'` (`8`) e `'Iii-Ivmm'` (`8`). El extractor preserva el texto literal; cualquier análisis categórico requiere normalización previa de mayúsculas y puntuación.[^migracion-wp]
- **Discrepancia verificada en `ID=5506`:** La ficha web `/detalle-sismo/?ID=5506` muestra `No procesada` (y hora `2026-10-21 16:09:43`), mientras que el resumen del informe PDF asociado (`informe_5506`) consigna `III - IV M.M.` (y `05:01:24 (local)`).[^migracion-wp]

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/sismology.schema.json`.
[^migracion-wp]: Anomalías de `intensidad_mm` y caso `ID=5506` en `/rules/migracion_portal_wordpress_2026.md`.
