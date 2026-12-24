---
type: Dataset
title: "Registros Diarios de Helicorders (Metadatos)"
description: "Bitácora acumulativa (append-only) de metadatos HTTP de los sismogramas GIF diarios publicados por el Observatorio San Calixto (sin binarios en Git)."
resource: "/data/registros_helicorders.csv"
status: draft
tags:
  - sismologia
  - bolivia
  - helicorders
  - metadatos
  - observatorio-san-calixto
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: osc-helis
    resource: "https://osc.org.bo/helis/"
    title: "Observatorio San Calixto — Red de Estaciones y Helicorders"
  - id: osc-terminos
    resource: "https://osc.org.bo/terminos-y-condiciones-de-uso/"
    title: "Observatorio San Calixto — Términos y Condiciones de Uso (2026-12-21)"
  - id: migracion-wp
    resource: "/rules/migracion_portal_wordpress_2026.md"
    title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Registros Diarios de Helicorders (Metadatos)"
      en: "Daily Helicorder Seismogram Metadata Log"
    alt_label:
      es:
        - "Bitácora de metadatos GIF de helicorders OSC"
      en:
        - "OSC Helicorder GIF Metadata Index"
  coverage:
    temporal:
      start: "2026-12-16"
      end: "2026-12-24"
      accrual_periodicity: null
    spatial_bbox: [-68.60, -19.15, -60.07, -15.99]
  contracts:
    - path: /data/registros_helicorders.schema.json
      sha256: 3e2ae7bff7893aa6d634be1081b1e98284d2331fc6e8ac098bef874ac9853cc9
      standard: tableschema/2.0
  distributions:
    - path: /data/registros_helicorders.csv
      sha256: 1ef6c2f0dcc214de1906b5004c39dcf94d6984b6636d0016cde8dcb361536f3c
      media_type: text/csv
      format: csv
      byte_size: 27442
    - path: /data/registros_helicorders.parquet
      sha256: b48ec4c9684944f30adb1b498224f5b2883dd50d4af387d06d9eadf3a9ba0d67
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 11234
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://osc.org.bo/helis/"
      engine: python
      job: obs_san_calixto_extract.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /datasets/estaciones_sismicas.md
    - predicate: skos:related
      path: /concepts/estacion_sismica.md
    - predicate: skos:related
      path: /rules/migracion_portal_wordpress_2026.md
---

# Registros Diarios de Helicorders (Metadatos)

Bitácora acumulativa (*append-only*) de metadatos HTTP (`url_gif`, `http_status`, `content_length_bytes`, `content_type`, `last_modified`) de los sismogramas diarios en formato GIF publicados por el Observatorio San Calixto (OSC) para sus `17` estaciones permanentes.[^osc-helis][^contrato-dp] No se almacenan archivos GIF binarios en este repositorio.

El snapshot actual abarca `137` registros entre el `2026-12-16` y el `2026-12-24` (todos con respuesta `HTTP 200`, `image/gif`, volumen acumulado en servidor de `23,860,150` bytes / `22.75 MiB`). El portal mantiene una ventana móvil estándar de `8` días por estación; excepcionalmente, `SOEV` sirve un noveno día (`2026-12-16`, `Last-Modified: Fri, 18 Dec 2026 01:03:46 GMT`).[^migracion-wp] **La sincronización automatizada queda suspendida desde el `2026-12-24`** (`accrual_periodicity: null`) a la espera de permiso previo por escrito del OSC.

## Aviso Legal, Términos de Uso del OSC (2026-12-21) y Propuesta de Almacenamiento

Los Términos y Condiciones de Uso del OSC (actualizados el `2026-12-21`)[^osc-terminos] restringen en su sección **§3** el *scraping masivo no autorizado o extracción automatizada de datos sin permiso previo por escrito*, e incluyen expresamente los *helicorders* bajo propiedad intelectual institucional en su sección **§5** (permitiendo visualización personal/no comercial y cita académica o periodística con atribución, prohibiendo alteración o reutilización comercial).

Por transparencia y respeto al origen:

- Este repositorio **no redistribuye** imágenes GIF binarias ni las incluye dentro del paquete ODKN.
- Cualquier iniciativa futura de archivado externo o extracción numérica de los sismogramas GIF debe tramitar previamente **autorización escrita del OSC** (`osc@osc.org.bo`). Los criterios técnicos y económicos para ese eventual PR independiente se documentan en la propuesta técnica `propuesta_almacenamiento_helicorders_gif.md` (comparando archivo híbrido externo con `SHA256SUMS`, repositorio hermano Git LFS y vectorización sola).

## Contratos Físicos y Distribuciones

Los tipos y restricciones residen en [registros_helicorders.schema.json](../data/registros_helicorders.schema.json) y [datapackage.yaml](../data/datapackage.yaml).[^contrato-dp] Variables asociadas: [Código de Estación (`codigo_estacion`)](../variables/codigo_estacion.md) y [Fecha de Sismograma (`fecha_sismograma`)](../variables/fecha_sismograma.md).

- `data/registros_helicorders.csv`: distribución tabular UTF-8 sin BOM (LF).
- `data/registros_helicorders.parquet`: espejo columnar tipado para DuckDB y Arrow.

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema físico `/data/registros_helicorders.schema.json`.
[^osc-helis]: Observatorio San Calixto (OSC), helicorders diarios de la red permanente, https://osc.org.bo/helis/.
[^osc-terminos]: Observatorio San Calixto (OSC), Términos y Condiciones de Uso (`§3` y `§5`), https://osc.org.bo/terminos-y-condiciones-de-uso/.
[^migracion-wp]: Detalles de la ventana móvil de 8 días, `SOEV` y términos de uso en `/rules/migracion_portal_wordpress_2026.md`.
