---
type: Dataset
title: "Publicaciones y Documentación del Observatorio San Calixto"
description: "Catálogo unificado de 214 documentos sísmicos oficiales del OSC (informes, boletines mensuales, anuales, especiales y normativa/prevención) sin almacenar PDFs binarios en Git."
resource: "/data/publicaciones_osc.csv"
status: draft
tags:
  - sismologia
  - bolivia
  - publicaciones
  - documentacion
  - observatorio-san-calixto
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: osc-docs
    resource: "https://osc.org.bo/documentacion/"
    title: "Observatorio San Calixto — Documentación (Informes y Boletines)"
  - id: osc-pubs
    resource: "https://osc.org.bo/publicaciones/"
    title: "Observatorio San Calixto — Boletines Especiales"
  - id: migracion-wp
    resource: "/rules/migracion_portal_wordpress_2026.md"
    title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Publicaciones y Documentación del Observatorio San Calixto"
      en: "San Calixto Observatory Publications & Documentation Catalog"
    alt_label:
      es:
        - "Catálogo documental OSC"
        - "Informes y boletines sísmicos de Bolivia"
      en:
        - "OSC Seismic Reports and Bulletins Index"
  coverage:
    temporal:
      start: "2016-03-23"
      end: "2026-10-21"
      accrual_periodicity: null
    spatial_bbox: [-69.64, -22.90, -57.45, -9.67]
  contracts:
    - path: /data/publicaciones_osc.schema.json
      sha256: 864c65f943151b88b91ed61ec101ce0c19ca15ed14d92697e453cfb1cb23ab7d
      standard: tableschema/2.0
  distributions:
    - path: /data/publicaciones_osc.csv
      sha256: 2b899048c65fd0d23bb87365e73f2c6cf155d20b3e50c5f5f5536d3467b0dfd4
      media_type: text/csv
      format: csv
      byte_size: 125453
    - path: /data/publicaciones_osc.parquet
      sha256: de9677a6aa6db2e088b4f634c54880a535e9ef9492e0cb6e4d106d584c822716
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 44988
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://osc.org.bo/documentacion/"
      engine: python
      job: obs_san_calixto_extract.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /classifications/tipos_publicacion_osc.md
    - predicate: skos:related
      path: /concepts/amenaza_sismica.md
    - predicate: skos:related
      path: /rules/migracion_portal_wordpress_2026.md
---

# Publicaciones y Documentación del Observatorio San Calixto

Catálogo estructurado unificado de `214` documentos sísmicos oficiales publicados en `osc.org.bo` (`214/214` PDFs verificados con `HTTP 200`, volumen remoto total `501,880,181` bytes / `478.63 MiB` sumando los `213` PDFs con cabecera `Content-Length` no nula; `bol_mensual_2018_03` es un PDF genuino de `0` bytes en el servidor del OSC y registra `content_length_bytes=""`, sin almacenar archivos binarios en Git).[^osc-docs][^osc-pubs][^contrato-dp] La columna `tipo_documento` está respaldada por la clasificación controlada [Tipos de Publicación del Observatorio San Calixto](../classifications/tipos_publicacion_osc.md):

- `boletin_mensual`: `128` boletines (`2016-04` a `2026-11`).
- `informe_sismico`: `68` informes (`2016-03-23` a `2026-10-21`), todos con `id_evento_relacionado`, resumen y portada vinculados al `100%` con [Sismología de Bolivia](sismologia_bolivia.md).
- `boletin_anual`: `10` boletines (`2016–2025`).
- `boletin_especial`: `4` publicaciones especiales (`2016–2019`; nótese que el boletín especial de `2016` sobre evento sospechoso consigna `2016-09-09` en el encabezado con una errata `2017` en el cuerpo original).
- `normativa_prevencion`: `4` documentos sísmicos y educativos (`NBDS.pdf`, `PSHBO_475_OSC.pdf`, `guia_orientacion_sismos.pdf` y `plan_familiar_emergencias.pdf`).

## Exclusión y Notas de Cobertura

- **Documento no sísmico excluido:** `/prevencion/politicas_prevencion.pdf` queda deliberadamente fuera del catálogo por tratarse de política institucional de protección no sísmica.[^migracion-wp]
- **Cobertura temporal declarada:** La columna temporal canónica `fecha_publicacion` solo está poblada en `informe_sismico` (`68`) y `boletin_especial` (`4`), cubriendo `2016-03-23` a `2026-10-21`; los boletines mensuales, anuales y documentos normativos se indexan mediante `anio` (y `mes` en mensuales).
- **Estado de sincronización (`2026-12-24`):** la extracción automatizada queda **suspendida** (`accrual_periodicity: null`) conforme a los Términos de Uso del OSC (`2026-12-21`, `§3`/`§5`), habilitable solo de forma manual con autorización escrita (`osc@osc.org.bo`).

## Contratos Físicos y Distribuciones

Los tipos y restricciones residen en [publicaciones_osc.schema.json](../data/publicaciones_osc.schema.json) y [datapackage.yaml](../data/datapackage.yaml).[^contrato-dp] Variables asociadas: [Tipo de Documento (`tipo_documento`)](../variables/tipo_documento.md) y [Fecha de Publicación (`fecha_publicacion`)](../variables/fecha_publicacion.md).

- `data/publicaciones_osc.csv`: distribución tabular UTF-8 sin BOM (LF).
- `data/publicaciones_osc.parquet`: espejo columnar tipado para DuckDB y Arrow.

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/publicaciones_osc.schema.json`.
[^osc-docs]: Observatorio San Calixto (OSC), documentación de informes sísmicos y boletines, https://osc.org.bo/documentacion/.
[^osc-pubs]: Observatorio San Calixto (OSC), boletines especiales y otras publicaciones, https://osc.org.bo/publicaciones/.
[^migracion-wp]: Detalles de exclusión de `politicas_prevencion.pdf` y hallazgos de informes en `/rules/migracion_portal_wordpress_2026.md`.
