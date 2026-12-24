---
okf_version: "0.3"
title: "Sismología de Bolivia — Observatorio San Calixto"
description: "Paquete abierto y autoexplicativo de sismología de Bolivia del Observatorio San Calixto (2009–2026): línea base histórica Joomla, portal activo WordPress, detecciones preliminares, estaciones, helicorders, publicaciones y glosario bajo OKF v0.3 y ODKN v0.4."
license: "CC-BY-4.0"
x-odkn:
  base_uri: https://github.com/andres-chirinos/sismos/bundles/osc/
  tlp_ceiling: "TLP:CLEAR"
  prefixes:
    dct: http://purl.org/dc/terms/
    dcat: http://www.w3.org/ns/dcat#
    skos: http://www.w3.org/2004/02/skos/core#
    wikidata: https://www.wikidata.org/wiki/
  type_map:
    Classification: data
    Crosswalk: data
---

# Sismología de Bolivia — Observatorio San Calixto

Paquete de conocimiento abierto (OKF v0.3 + ODKN v0.4) que preserva la historia sismológica del Observatorio San Calixto (OSC) tras la migración de su portal Joomla a WordPress en diciembre de 2026, integrando siete conjuntos tabulares sin binarios pesados, ontología del glosario institucional, clasificaciones, crosswalks, reglas metodológicas y computaciones DuckDB reproducibles.

## Datasets

* [Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)](datasets/sismologia_bolivia.md) - Serie activa (`4,812` filas, `ID=1..5605`) con `intensidad_mm`, `fecha_hora_utc`, enlaces a informes y tildes reparadas.
* [Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)](datasets/sismologia_bolivia_historica.md) - Línea base inmutable (`4,777` filas, `ID=1..5602`) que preserva `responsable`, `referencias`, precisión histórica y los eventos retirados (`5537`, `5539`).
* [Detecciones Sísmicas Preliminares (`auto_bul`)](datasets/sismologia_preliminar.md) - Registro acumulativo (*append-only*) de `44` detecciones automáticas preliminares (`ID=1..49`).
* [Estaciones Sísmicas del Observatorio San Calixto](datasets/estaciones_sismicas.md) - Catálogo de las `17` estaciones permanentes con sus `6` prefijos FDSN `CHA_NET_LOC`.
* [Registros Diarios de Helicorders (Metadatos)](datasets/registros_helicorders.md) - Bitácora acumulativa de metadatos HTTP (`137` filas, `22.75 MiB` en servidor) sin almacenar GIF binarios en Git.
* [Publicaciones y Documentación del Observatorio San Calixto](datasets/publicaciones_osc.md) - Catálogo unificado de `214` documentos sísmicos oficiales (`478.63 MiB` en servidor) sin almacenar PDFs en Git.
* [Glosario Sísmico Institucional del OSC](datasets/glosario_sismico.md) - Tabla de `72` términos sísmicos en `17` pestañas alfabéticas de `/cultura/`.

Ver catálogo completo en [datasets/index.md](datasets/index.md).

## Conceptos de Dominio y Glosario

* [Índice de Conceptos del Dominio Sísmico](concepts/index.md) - `7` conceptos nucleares ([Sismo](concepts/sismo.md), [Escala de Richter](concepts/escala_richter.md), [Profundidad Focal](concepts/profundidad_focal.md), [Intensidad de Mercalli Modificada](concepts/intensidad_mercalli.md), [Detección Sísmica Preliminar](concepts/deteccion_sismica_preliminar.md), [Estación Sísmica](concepts/estacion_sismica.md), [Amenaza Sísmica](concepts/amenaza_sismica.md)) más los `72` términos del glosario A–Z (`77` archivos de concepto en total).

## Clasificaciones y Crosswalks

* [Clasificaciones](classifications/index.md) - `4` tablas controladas: [Departamentos de Bolivia (ISO 3166-2:BO)](classifications/departamentos_bolivia.md), [Categorías de Profundidad Focal (estándar)](classifications/profundidad_focal_categorias.md), [Categorías de Profundidad Focal — OSC 2026](classifications/profundidad_focal_osc_2026.md) y [Tipos de Publicación OSC](classifications/tipos_publicacion_osc.md).
* [Crosswalks](crosswalks/index.md) - [Crosswalk de Profundidad Focal: 70/300 km a OSC 75/350 km](crosswalks/profundidad_70_300_a_osc_75_350.md) con pesos geométricos uniformes de referencia y advertencia estadística.

## Variables

* [Índice de Variables y Schema Index](variables/index.md) - `13` variables Contract-First DRY enlazadas mediante `/data/datapackage.yaml#<recurso>/<campo>` (`id_evento`, `enlace_detalle`, `enlace_detalle_legado`, `magnitud`, `profundidad`, `intensidad_mm`, `region_base`, `fecha_hora_registro`, `fecha_hora_utc`, `tipo_documento`, `codigo_estacion`, `fecha_sismograma`, `fecha_publicacion`).

## Computaciones

* [Catálogo Sísmico Unificado (Histórico Joomla + Activo WordPress)](computations/catalogo_sismico_unificado.md) - `FULL OUTER JOIN` DuckDB sobre `id_evento` (`4,814` registros únicos).
* [Cruce de Detecciones Preliminares vs. Eventos Validados](computations/cruce_preliminares_vs_validados.md) - Emparejamiento espacio-temporal Haversine con preservación de no coincidentes.
* [Resumen Sísmico Anual Deduplicado](computations/resumen_sismico_anual.md) - Indicadores anuales sobre el catálogo unificado bajo ambos esquemas de profundidad.
* [Filtro de Sismos en Bolivia con Clasificación de Profundidad Focal](computations/filtro_sismos_bolivia.md) - Eventos deduplicados en el bounding box de Bolivia con ambas clasificaciones.
* [Triangulación Multiagencia en el Cuadrante de Bolivia (OSC + Bundles Hermanos FDSN)](computations/triangulacion_multiagencia_bolivia.md) - Consulta DuckDB federada que triangula soluciones OSC con bundles hermanos FDSN en `[-75.0, -28.0, -52.0, -5.0]`.

## Reglas

* [Regímenes Históricos y Advertencias de Calidad del Catálogo OSC](rules/regimenes_historicos_osc.md) - Siete regímenes históricos y anomalías empíricas (`2009–2026`).
* [Deduplicación de Eventos, Filtro Espacial y Tratamiento de Profundidades Nulas](rules/deduplicacion_y_filtro_espacial.md) - Criterios normativos de deduplicación (`id_evento` y firma física), bbox Bolivia y `sin_dato_numerico`.
* [Cambio de Umbrales de Profundidad Focal del Portal OSC 2026](rules/cambio_umbrales_profundidad_osc_2026.md) - Transición `< 70 / 70–<300 / >= 300` a `0–75 / 75–350 / > 350 km`.
* [Migración del Portal Joomla a WordPress OSC (diciembre de 2026)](rules/migracion_portal_wordpress_2026.md) - Inventario completo de cambios, precisión real, anomalías en vivo, términos de uso del OSC (`2026-12-21`) y suspensión de extracción automatizada.
* [Federación de Fuentes Sísmicas Abiertas para Triangulación alrededor de Bolivia](rules/federacion_fuentes_triangulacion_bolivia.md) - Contrato FDSN interoperable y hoja de ruta de repositorios ODKN hermanos (EE.UU., Europa, Brasil, Perú, Chile y Argentina).

## Registro de Curación

* [Registro de Curación](log.md) - Bitácora cronológica de migraciones, verificaciones y cambios estructurales.
