# Variables

* [Identificador de Evento (`id_evento`)](id_evento.md) - Clave primaria entera compartida entre el catálogo histórico congelado Joomla y el catálogo activo WordPress del OSC.
* [Enlace de Detalle (`enlace_detalle`)](enlace_detalle.md) - URL canónica del boletín individual en el portal WordPress (`https://osc.org.bo/detalle-sismo/?ID=<N>`) y relación con duplicaciones físicas.
* [Enlace de Detalle Legado (`enlace_detalle_legado`)](enlace_detalle_legado.md) - URL histórica preservada del portal Joomla retirado para los `4,775` eventos coincidentes.
* [Magnitud (`magnitud`)](magnitud.md) - Definición semántica Contract-First de la magnitud sísmica reportada por el Observatorio San Calixto.
* [Profundidad (`profundidad`)](profundidad.md) - Definición semántica de la profundidad focal numérica, ambos esquemas de umbrales (estándar y OSC 2026) y tratamiento de nulos históricos.
* [Intensidad Mercalli Modificada (`intensidad_mm`)](intensidad_mm.md) - Intensidad macrosísmica textual incorporada por el portal WordPress 2026 (con advertencia de normalización `ucwords` y caso `ID=5506`).
* [Región Base (`region_base`)](region_base.md) - Denominación geográfica de los boletines OSC, reparación de tildes en 2026 y pautas de normalización frente a departamentos de Bolivia.
* [Fecha y Hora de Registro (`fecha_hora_registro`)](fecha_hora_registro.md) - Marca temporal local (`America/La_Paz`, UTC-4) de ocurrencia del evento sísmico y caveats de cobertura longitudinal.
* [Fecha y Hora UTC (`fecha_hora_utc`)](fecha_hora_utc.md) - Columna temporal canónica en UTC incorporada en el portal WordPress para `sismology` y `sismology_preliminar`.
* [Tipo de Documento (`tipo_documento`)](tipo_documento.md) - Clasificación exacta de las cinco familias documentales sísmicas en `publicaciones_osc`.
* [Código de Estación (`codigo_estacion`)](codigo_estacion.md) - Código FDSN/OSC de la estación sísmica que enlaza `registros_helicorders` con `estaciones_sismicas`.
* [Fecha de Sismograma (`fecha_sismograma`)](fecha_sismograma.md) - Fecha diaria canónica en hora de Bolivia para los metadatos de helicorders GIF.
* [Fecha de Publicación (`fecha_publicacion`)](fecha_publicacion.md) - Fecha de referencia o emisión disponible para informes sísmicos y boletines especiales en `publicaciones_osc`.

## Schema Index

| Resource | Column | Type | Local Variable | Relation |
| :--- | :--- | :--- | :--- | :--- |
| `departamentos_bolivia` | `code` | `string` | — | — |
| `departamentos_bolivia` | `label` | `string` | — | — |
| `departamentos_bolivia` | `notes` | `string` | — | — |
| `departamentos_bolivia` | `parent_code` | `string` | — | — |
| `departamentos_bolivia` | `valid_from` | `date` | — | — |
| `departamentos_bolivia` | `valid_to` | `date` | — | — |
| `estaciones_sismicas` | `canales` | `string` | — | — |
| `estaciones_sismicas` | `capturado_en` | `string` | — | — |
| `estaciones_sismicas` | `caracteristicas` | `string` | — | — |
| `estaciones_sismicas` | `codigo_estacion` | `string` | — | — |
| `estaciones_sismicas` | `fuente` | `string` | — | — |
| `estaciones_sismicas` | `latitud` | `number` | — | — |
| `estaciones_sismicas` | `longitud` | `number` | — | — |
| `estaciones_sismicas` | `prefijo_fdsn` | `string` | — | — |
| `estaciones_sismicas` | `region` | `string` | — | — |
| `estaciones_sismicas` | `tipo_sensor` | `string` | — | — |
| `estaciones_sismicas` | `transmision` | `string` | — | — |
| `estaciones_sismicas` | `url_foto` | `string (uri)` | — | — |
| `estaciones_sismicas` | `url_pagina` | `string (uri)` | — | — |
| `glosario_sismico` | `capturado_en` | `string` | — | — |
| `glosario_sismico` | `definicion` | `string` | — | — |
| `glosario_sismico` | `fuente` | `string` | — | — |
| `glosario_sismico` | `letra` | `string` | — | — |
| `glosario_sismico` | `slug` | `string` | — | — |
| `glosario_sismico` | `termino` | `string` | — | — |
| `glosario_sismico` | `url_fuente` | `string (uri)` | — | — |
| `profundidad_70_300_a_osc_75_350` | `cardinality` | `string` | — | — |
| `profundidad_70_300_a_osc_75_350` | `rule_ref` | `string` | — | — |
| `profundidad_70_300_a_osc_75_350` | `source_code` | `string` | — | — |
| `profundidad_70_300_a_osc_75_350` | `target_code` | `string` | — | — |
| `profundidad_70_300_a_osc_75_350` | `valid_from` | `date` | — | — |
| `profundidad_70_300_a_osc_75_350` | `valid_to` | `date` | — | — |
| `profundidad_70_300_a_osc_75_350` | `weight` | `number` | — | — |
| `profundidad_focal_categorias` | `code` | `string` | — | — |
| `profundidad_focal_categorias` | `label` | `string` | — | — |
| `profundidad_focal_categorias` | `notes` | `string` | — | — |
| `profundidad_focal_categorias` | `parent_code` | `string` | — | — |
| `profundidad_focal_categorias` | `valid_from` | `date` | — | — |
| `profundidad_focal_categorias` | `valid_to` | `date` | — | — |
| `profundidad_focal_osc_2026` | `code` | `string` | — | — |
| `profundidad_focal_osc_2026` | `label` | `string` | — | — |
| `profundidad_focal_osc_2026` | `notes` | `string` | — | — |
| `profundidad_focal_osc_2026` | `parent_code` | `string` | — | — |
| `profundidad_focal_osc_2026` | `valid_from` | `date` | — | — |
| `profundidad_focal_osc_2026` | `valid_to` | `date` | — | — |
| `publicaciones_osc` | `anio` | `integer` | — | — |
| `publicaciones_osc` | `capturado_en` | `string` | — | — |
| `publicaciones_osc` | `content_length_bytes` | `integer` | — | — |
| `publicaciones_osc` | `fecha_publicacion` | `date (%Y-%m-%d)` | [fecha_publicacion.md](fecha_publicacion.md) | — |
| `publicaciones_osc` | `fuente` | `string` | — | — |
| `publicaciones_osc` | `http_status` | `integer` | — | — |
| `publicaciones_osc` | `id_evento_relacionado` | `integer` | — | — |
| `publicaciones_osc` | `id_publicacion` | `string` | — | — |
| `publicaciones_osc` | `mes` | `integer` | — | — |
| `publicaciones_osc` | `resumen` | `string` | — | — |
| `publicaciones_osc` | `tipo_documento` | `string` | [tipo_documento.md](tipo_documento.md) | `dct:conformsTo` -> `/classifications/tipos_publicacion_osc.md`; `skos:exactMatch` -> `/classifications/tipos_publicacion_osc.md` |
| `publicaciones_osc` | `titulo` | `string` | — | — |
| `publicaciones_osc` | `url_pagina` | `string (uri)` | — | — |
| `publicaciones_osc` | `url_pdf` | `string (uri)` | — | — |
| `publicaciones_osc` | `url_portada` | `string (uri)` | — | — |
| `registros_helicorders` | `capturado_en` | `string` | — | — |
| `registros_helicorders` | `codigo_estacion` | `string` | [codigo_estacion.md](codigo_estacion.md) | — |
| `registros_helicorders` | `content_length_bytes` | `integer` | — | — |
| `registros_helicorders` | `content_type` | `string` | — | — |
| `registros_helicorders` | `fecha_sismograma` | `date (%Y-%m-%d)` | [fecha_sismograma.md](fecha_sismograma.md) | — |
| `registros_helicorders` | `http_status` | `integer` | — | — |
| `registros_helicorders` | `last_modified` | `string` | — | — |
| `registros_helicorders` | `prefijo_fdsn` | `string` | — | — |
| `registros_helicorders` | `registro_id` | `string` | — | — |
| `registros_helicorders` | `url_gif` | `string (uri)` | — | — |
| `sismology` | `capturado_en` | `string` | — | — |
| `sismology` | `distancia_epicentral` | `string` | — | — |
| `sismology` | `enlace_detalle` | `string (uri)` | [enlace_detalle.md](enlace_detalle.md) | — |
| `sismology` | `enlace_detalle_legado` | `string (uri)` | [enlace_detalle_legado.md](enlace_detalle_legado.md) | — |
| `sismology` | `fecha_hora_registro` | `string` | [fecha_hora_registro.md](fecha_hora_registro.md) | — |
| `sismology` | `fecha_hora_utc` | `datetime (%Y-%m-%d %H:%M:%S)` | [fecha_hora_utc.md](fecha_hora_utc.md) | — |
| `sismology` | `fuente` | `string` | — | — |
| `sismology` | `id_evento` | `integer` | [id_evento.md](id_evento.md) | — |
| `sismology` | `informe_sismico_id` | `integer` | — | — |
| `sismology` | `intensidad_mm` | `string` | [intensidad_mm.md](intensidad_mm.md) | — |
| `sismology` | `latitud` | `number` | — | — |
| `sismology` | `longitud` | `number` | — | — |
| `sismology` | `magnitud` | `number` | [magnitud.md](magnitud.md) | — |
| `sismology` | `observaciones` | `string` | — | — |
| `sismology` | `profundidad` | `number` | [profundidad.md](profundidad.md) | — |
| `sismology` | `region_base` | `string` | [region_base.md](region_base.md) | `skos:closeMatch` -> `/classifications/departamentos_bolivia.md` |
| `sismology_historica` | `distancia_epicentral` | `string` | — | — |
| `sismology_historica` | `enlace_detalle` | `string (uri)` | — | — |
| `sismology_historica` | `enlace_detalle_legado` | `string (uri)` | — | — |
| `sismology_historica` | `fecha_hora_registro` | `datetime (%Y-%m-%d %H:%M:%S)` | — | — |
| `sismology_historica` | `fuente` | `string` | — | — |
| `sismology_historica` | `id_evento` | `integer` | — | — |
| `sismology_historica` | `latitud` | `number` | — | — |
| `sismology_historica` | `longitud` | `number` | — | — |
| `sismology_historica` | `magnitud` | `number` | — | — |
| `sismology_historica` | `observaciones` | `string` | — | — |
| `sismology_historica` | `profundidad` | `number` | — | — |
| `sismology_historica` | `referencias` | `string` | — | — |
| `sismology_historica` | `region_base` | `string` | — | — |
| `sismology_historica` | `responsable` | `string` | — | — |
| `sismology_preliminar` | `capturado_en` | `string` | — | — |
| `sismology_preliminar` | `distancia_epicentral` | `string` | — | — |
| `sismology_preliminar` | `enlace_detalle` | `string (uri)` | — | — |
| `sismology_preliminar` | `estado_etiqueta` | `string` | — | — |
| `sismology_preliminar` | `fecha_hora_registro` | `string` | — | — |
| `sismology_preliminar` | `fecha_hora_utc` | `datetime (%Y-%m-%d %H:%M:%S)` | — | — |
| `sismology_preliminar` | `fuente` | `string` | — | — |
| `sismology_preliminar` | `id_preliminar` | `integer` | — | — |
| `sismology_preliminar` | `intensidad_mm` | `string` | — | — |
| `sismology_preliminar` | `latitud` | `number` | — | — |
| `sismology_preliminar` | `longitud` | `number` | — | — |
| `sismology_preliminar` | `magnitud` | `number` | — | — |
| `sismology_preliminar` | `observaciones` | `string` | — | — |
| `sismology_preliminar` | `profundidad` | `number` | — | — |
| `sismology_preliminar` | `region_base` | `string` | — | — |
| `tipos_publicacion_osc` | `code` | `string` | — | — |
| `tipos_publicacion_osc` | `label` | `string` | — | — |
| `tipos_publicacion_osc` | `notes` | `string` | — | — |
| `tipos_publicacion_osc` | `parent_code` | `string` | — | — |
| `tipos_publicacion_osc` | `valid_from` | `date` | — | — |
| `tipos_publicacion_osc` | `valid_to` | `date` | — | — |
