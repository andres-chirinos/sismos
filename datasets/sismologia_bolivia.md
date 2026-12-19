---
type: Dataset
title: "Sismología de Bolivia — Catálogo Histórico del Observatorio San Calixto"
description: "Catálogo histórico de eventos sísmicos registrados en Bolivia y su entorno regional por el Observatorio San Calixto (2009–2026), con contrato Frictionless Data Package y distribuciones CSV y Parquet."
resource: "/data/sismology.csv"
tags:
  - sismologia
  - bolivia
  - observatorio-san-calixto
  - geofisica
  - "TLP:CLEAR"
sources:
  - id: contrato-dp
    resource: "/data/datapackage.yaml"
    title: "Data Package de Sismología de Bolivia"
  - id: osc-portal
    resource: "https://www.osc.org.bo"
    title: "Observatorio San Calixto (OSC)"
  - id: regimenes-osc
    resource: "/rules/regimenes_historicos_osc.md"
    title: "Regímenes Históricos y Advertencias de Calidad del Catálogo OSC"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Sismología de Bolivia — Catálogo Histórico del Observatorio San Calixto"
      en: "Bolivia Seismology — San Calixto Observatory Historical Catalog"
    alt_label:
      es:
        - "Catálogo sísmico de Bolivia"
        - "Registro de sismos OSC"
      en:
        - "Bolivia Earthquake Catalog"
        - "OSC Seismic Bulletins"
  coverage:
    temporal:
      start: "2009-04-18T11:29:00-04:00"
      end: "2026-12-19T00:19:09-04:00"
      accrual_periodicity: "PT12H"
    spatial_bbox: [-69.64, -22.90, -57.45, -9.67]
  metadata:
    - path: /data/datapackage.yaml
      sha256: ec4038df5e28ce93259615fba1209386dcd353e7f5a011ab9cb15bf31dbfe218
      standard: datapackage/2.0
      publisher:
        name: "Observatorio San Calixto"
        ref: "https://www.osc.org.bo"
      license: "CC-BY-4.0"
  contracts:
    - path: /data/sismology.schema.json
      sha256: fd40679cdba52564b89a798b1cc8a2cf5b2f911dc2cbe074ab83cf507124d604
      standard: tableschema/2.0
      sla:
        freshness: "P1D"
  distributions:
    - path: /data/sismology.csv
      sha256: 4ffb39aa0fb5bb15024d1f53319ac8a35729946d81fa7c1f9ff050a82ef033da
      media_type: text/csv
      format: csv
      byte_size: 2173552
    - path: /data/sismology.parquet
      sha256: 66098828a6f5f4e13a9cd7c51adf1d744a55687e9ab453ba0594d66e6dff856f
      media_type: application/vnd.apache.parquet
      format: parquet
      byte_size: 350939
  lineage:
    - relation: prov:wasDerivedFrom
      ref: "https://www.osc.org.bo"
      engine: python
      job: obs_san_calixto_extract.py
      repository: "https://github.com/andres-chirinos/sismos"
  relations:
    - predicate: dct:spatial
      ref: wikidata:Q750
    - predicate: skos:related
      path: /concepts/sismo.md
    - predicate: skos:related
      path: /concepts/escala_richter.md
    - predicate: skos:related
      path: /concepts/profundidad_focal.md
---

# Sismología de Bolivia — Catálogo Histórico del Observatorio San Calixto

Catálogo histórico de eventos sísmicos registrados en Bolivia y su entorno regional a partir de los boletines diarios publicados por el Observatorio San Calixto (OSC), centro oficial de monitoreo sismológico en Bolivia.[^osc-portal] El conjunto comprende `4,764` registros recopilados entre el `2009-04-18` y el `2026-12-11` (`America/La_Paz`, UTC-4) con actualización periódica cada `12` horas.[^contrato-dp]

## Contratos Físicos y Distribuciones

Siguiendo el principio *Contract-First DRY*, los nombres, tipos físicos, formatos y restricciones de todas las columnas se definen exclusivamente en el paquete [datapackage.yaml](../data/datapackage.yaml) y el esquema [sismology.schema.json](../data/sismology.schema.json), sin duplicación en Markdown.[^contrato-dp] El catálogo se distribuye en dos formatos equivalentes:

- `data/sismology.csv`: distribución tabular UTF-8 de intercambio universal.
- `data/sismology.parquet`: distribución columnar optimizada para consultas analíticas en DuckDB y motores compatibles con Arrow.

## Variables Clave y Conceptos de Dominio

La semántica analítica de los campos críticos se documenta de forma selectiva en `variables/`:

- [Magnitud (`magnitud`)](../variables/magnitud.md), relacionada con [Escala de Richter](../concepts/escala_richter.md).
- [Profundidad (`profundidad`)](../variables/profundidad.md), vinculada a [Profundidad Focal](../concepts/profundidad_focal.md) y [Categorías de Profundidad Focal](../classifications/profundidad_focal_categorias.md).
- [Región Base (`region_base`)](../variables/region_base.md), alineable con [Departamentos de Bolivia (ISO 3166-2:BO)](../classifications/departamentos_bolivia.md).
- [Fecha y Hora de Registro (`fecha_hora_registro`)](../variables/fecha_hora_registro.md).
- [Enlace de Detalle (`enlace_detalle`)](../variables/enlace_detalle.md).

## Regímenes Metodológicos y Consultas Sancionadas

Antes de agregar series anuales o indicadores nacionales, es indispensable considerar los seis regímenes históricos y advertencias de calidad (profundidad cualitativa `2009–2015`, salto de cobertura desde `2016`, duplicaciones de boletines y eventos fuera de Bolivia) documentados en [Regímenes Históricos y Advertencias de Calidad del Catálogo OSC](../rules/regimenes_historicos_osc.md).[^regimenes-osc]

Para garantizar resultados reproducibles conforme a [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](../rules/deduplicacion_y_filtro_espacial.md), utilice las consultas DuckDB sancionadas del paquete:

- [Resumen Sísmico Anual Deduplicado](../computations/resumen_sismico_anual.md)
- [Filtro de Sismos en Bolivia con Clasificación de Profundidad Focal](../computations/filtro_sismos_bolivia.md)

[^contrato-dp]: Data Package (`/data/datapackage.yaml`) y Table Schema (`/data/sismology.schema.json`) del catálogo sísmico.
[^osc-portal]: Observatorio San Calixto (OSC), boletines sísmicos diarios y archivo histórico, https://www.osc.org.bo.
[^regimenes-osc]: Diagnóstico de regímenes históricos y calidad en `/rules/regimenes_historicos_osc.md`.
