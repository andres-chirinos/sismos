---
type: Variable
title: "Enlace de Detalle Legado (`enlace_detalle_legado`)"
description: "URL histórica preservada del portal Joomla retirado del OSC para trazabilidad de los eventos coincidentes con la línea base congelada."
resource: "/data/datapackage.yaml#sismology/enlace_detalle_legado"
tags:
  - variable
  - sismologia
  - identificador
  - legado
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
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /datasets/sismologia_bolivia_historica.md
---

# Enlace de Detalle Legado (`enlace_detalle_legado`)

Conserva la URL histórica exacta del portal Joomla retirado (`https://www.osc.org.bo/index.php?option=com_content&view=article&id=50&ID=<id_evento>`) para garantizar trazabilidad de citas anteriores a diciembre de 2026.[^contrato-dp][^migracion-wp]

Las restricciones de formato y nulabilidad residen en [sismology.schema.json](../data/sismology.schema.json).[^contrato-dp]

## Estado Operativo

- **Enlaces retirados en origen:** Tras la migración a WordPress, las antiguas URLs Joomla redirigen a la página principal ignorando el parámetro `ID=`, por lo que este campo tiene valor **documental y de archivo**, no de navegación activa.[^migracion-wp]
- **Cobertura:** Está poblado en los `4,775` registros de [Sismología de Bolivia (Catálogo Activo)](../datasets/sismologia_bolivia.md) que coinciden con [Catálogo Histórico Congelado](../datasets/sismologia_bolivia_historica.md), y permanece vacío en los `37` registros presentes únicamente en el portal WordPress (`36` huecos antiguos más `ID=5605` y posteriores).

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/sismology.schema.json`.
[^migracion-wp]: Redirección rota del portal Joomla en `/rules/migracion_portal_wordpress_2026.md`.
