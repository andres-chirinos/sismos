# Variables

* [Identificador de Evento Consolidado (`evento_consolidado_id`)](evento_consolidado_id.md) - Clave primaria determinística que agrupa todas las soluciones multiagencia de un mismo evento físico.
* [Fecha y Hora UTC Preferida (`fecha_hora_utc`)](fecha_hora_utc.md) - Tiempo de origen UTC de la solución hipocentral preferida del evento consolidado.
* [Magnitud Preferida (`magnitud_preferida`)](magnitud_preferida.md) - Magnitud seleccionada según la jerarquía científica (`GCMT Mw > GFZ > USGS > ISC > OSC > CSN > EMSC > USP-BR`).
* [Profundidad Preferida (`profundidad_preferida_km`)](profundidad_preferida_km.md) - Profundidad focal en kilómetros de la solución hipocentral preferida (`ISC > CSN reloc > OSC > USGS > GFZ > EMSC > USP-BR > GCMT`).
* [Número de Fuentes Concordantes (`n_fuentes`)](n_fuentes.md) - Cantidad de agencias/bundles independientes que detectaron y triangulan el mismo evento físico.
* [Atribución Multiagencia (`atribucion_fuentes`)](atribucion_fuentes.md) - Cita institucional estructurada con todas las agencias e identificadores fuente que contribuyen al evento consolidado.

## Schema Index

| Resource | Column | Type | Local Variable | Relation |
| :--- | :--- | :--- | :--- | :--- |
| `agencias_atribucion` | `agencia_codigo` | `string` | — | — |
| `agencias_atribucion` | `atribucion_oficial` | `string` | — | — |
| `agencias_atribucion` | `bundle_origen` | `string` | — | — |
| `agencias_atribucion` | `estado_extraccion` | `string` | — | — |
| `agencias_atribucion` | `licencia_spdx` | `string` | — | — |
| `agencias_atribucion` | `nombre_institucional` | `string` | — | — |
| `agencias_atribucion` | `pais_o_region` | `string` | — | — |
| `agencias_atribucion` | `url_evento_plantilla` | `string` | — | — |
| `agencias_atribucion` | `url_portal` | `string (uri)` | — | — |
| `sismos_consolidado` | `agencia_hipocentro_preferida` | `string` | — | — |
| `sismos_consolidado` | `agencia_magnitud_preferida` | `string` | — | — |
| `sismos_consolidado` | `atribucion_fuentes` | `string` | [atribucion_fuentes.md](atribucion_fuentes.md) | — |
| `sismos_consolidado` | `categoria_profundidad_estandar` | `string` | — | — |
| `sismos_consolidado` | `categoria_profundidad_osc_2026` | `string` | — | — |
| `sismos_consolidado` | `dip_1` | `integer` | — | — |
| `sismos_consolidado` | `en_bolivia_bbox` | `boolean` | — | — |
| `sismos_consolidado` | `evento_consolidado_id` | `string` | [evento_consolidado_id.md](evento_consolidado_id.md) | — |
| `sismos_consolidado` | `fecha_hora_bolivia` | `string` | — | — |
| `sismos_consolidado` | `fecha_hora_utc` | `datetime (%Y-%m-%d %H:%M:%S)` | [fecha_hora_utc.md](fecha_hora_utc.md) | — |
| `sismos_consolidado` | `fuentes_lista` | `string` | — | — |
| `sismos_consolidado` | `intensidad_mm_osc` | `string` | — | — |
| `sismos_consolidado` | `latitud_consenso` | `number` | — | — |
| `sismos_consolidado` | `latitud_preferida` | `number` | — | — |
| `sismos_consolidado` | `licencias_involucradas` | `string` | — | — |
| `sismos_consolidado` | `longitud_consenso` | `number` | — | — |
| `sismos_consolidado` | `longitud_preferida` | `number` | — | — |
| `sismos_consolidado` | `magnitud_consenso` | `number` | — | — |
| `sismos_consolidado` | `magnitud_preferida` | `number` | [magnitud_preferida.md](magnitud_preferida.md) | — |
| `sismos_consolidado` | `max_distancia_epicentral_km` | `number` | — | — |
| `sismos_consolidado` | `mw_gcmt` | `number` | — | — |
| `sismos_consolidado` | `n_fuentes` | `integer` | [n_fuentes.md](n_fuentes.md) | — |
| `sismos_consolidado` | `n_registros_origen` | `integer` | — | — |
| `sismos_consolidado` | `profundidad_consenso_km` | `number` | — | — |
| `sismos_consolidado` | `profundidad_preferida_km` | `number` | [profundidad_preferida_km.md](profundidad_preferida_km.md) | — |
| `sismos_consolidado` | `rake_1` | `integer` | — | — |
| `sismos_consolidado` | `region_referencia` | `string` | — | — |
| `sismos_consolidado` | `std_latitud` | `number` | — | — |
| `sismos_consolidado` | `std_longitud` | `number` | — | — |
| `sismos_consolidado` | `std_magnitud` | `number` | — | — |
| `sismos_consolidado` | `std_profundidad_km` | `number` | — | — |
| `sismos_consolidado` | `strike_1` | `integer` | — | — |
| `sismos_consolidado` | `subagencias_contribuyentes` | `string` | — | — |
| `sismos_consolidado` | `tipo_magnitud_preferida` | `string` | — | — |
| `sismos_fuentes_enlace` | `agencia_codigo` | `string` | — | — |
| `sismos_fuentes_enlace` | `autor_solucion` | `string` | — | — |
| `sismos_fuentes_enlace` | `contribuyente_original` | `string` | — | — |
| `sismos_fuentes_enlace` | `delta_segundos_consenso` | `number` | — | — |
| `sismos_fuentes_enlace` | `distancia_consenso_km` | `number` | — | — |
| `sismos_fuentes_enlace` | `es_hipocentro_preferido` | `boolean` | — | — |
| `sismos_fuentes_enlace` | `es_magnitud_preferida` | `boolean` | — | — |
| `sismos_fuentes_enlace` | `evento_consolidado_id` | `string` | — | — |
| `sismos_fuentes_enlace` | `evento_id_agencia` | `string` | — | — |
| `sismos_fuentes_enlace` | `fecha_hora_utc` | `datetime (%Y-%m-%d %H:%M:%S)` | — | — |
| `sismos_fuentes_enlace` | `latitud` | `number` | — | — |
| `sismos_fuentes_enlace` | `licencia_origen` | `string` | — | — |
| `sismos_fuentes_enlace` | `longitud` | `number` | — | — |
| `sismos_fuentes_enlace` | `magnitud` | `number` | — | — |
| `sismos_fuentes_enlace` | `profundidad_km` | `number` | — | — |
| `sismos_fuentes_enlace` | `tipo_magnitud` | `string` | — | — |
