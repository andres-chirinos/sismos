# Variables

* [Identificador de Evento de Agencia (`evento_id_agencia`)](evento_id_agencia.md) - Clave primaria opaca asignada por Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory para trazar y atribuir cada evento en cruces multiagencia.
* [Fecha y Hora de Origen UTC (`fecha_hora_utc`)](fecha_hora_utc.md) - Marca temporal de origen en UTC (YYYY-MM-DD HH:MM:SS) utilizada como eje de sincronización y triangulación multiagencia en Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory.
* [Magnitud Sísmica (`magnitud`)](magnitud.md) - Magnitud sísmica preferida reportada por Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory, acompañada por su escala explícita en `tipo_magnitud`.
* [Profundidad Focal (`profundidad_km`)](profundidad_km.md) - Profundidad hipocentral en kilómetros reportada por Global Centroid Moment Tensor (Global CMT) Project — Lamont-Doherty Earth Observatory (positiva hacia abajo).

## Schema Index

| Resource | Column | Type | Local Variable | Relation |
| :--- | :--- | :--- | :--- | :--- |
| `gcmt_moment_tensors` | `agencia_codigo` | `string` | — | — |
| `gcmt_moment_tensors` | `atribucion_texto` | `string` | — | — |
| `gcmt_moment_tensors` | `autor_solucion` | `string` | — | — |
| `gcmt_moment_tensors` | `capturado_en` | `string` | — | — |
| `gcmt_moment_tensors` | `catalogo_origen` | `string` | — | — |
| `gcmt_moment_tensors` | `contribuyente_original` | `string` | — | — |
| `gcmt_moment_tensors` | `dip_1` | `integer` | — | — |
| `gcmt_moment_tensors` | `dip_2` | `integer` | — | — |
| `gcmt_moment_tensors` | `evento_id_agencia` | `string` | [evento_id_agencia.md](evento_id_agencia.md) | — |
| `gcmt_moment_tensors` | `fecha_hora_utc` | `datetime (%Y-%m-%d %H:%M:%S)` | [fecha_hora_utc.md](fecha_hora_utc.md) | — |
| `gcmt_moment_tensors` | `id_contribuyente` | `string` | — | — |
| `gcmt_moment_tensors` | `latitud` | `number` | — | — |
| `gcmt_moment_tensors` | `licencia_origen` | `string` | — | — |
| `gcmt_moment_tensors` | `longitud` | `number` | — | — |
| `gcmt_moment_tensors` | `magnitud` | `number` | [magnitud.md](magnitud.md) | — |
| `gcmt_moment_tensors` | `momento_escalar_dyn_cm` | `number` | — | — |
| `gcmt_moment_tensors` | `profundidad_km` | `number` | [profundidad_km.md](profundidad_km.md) | — |
| `gcmt_moment_tensors` | `rake_1` | `integer` | — | — |
| `gcmt_moment_tensors` | `rake_2` | `integer` | — | — |
| `gcmt_moment_tensors` | `region_texto` | `string` | — | — |
| `gcmt_moment_tensors` | `strike_1` | `integer` | — | — |
| `gcmt_moment_tensors` | `strike_2` | `integer` | — | — |
| `gcmt_moment_tensors` | `tipo_evento` | `string` | — | — |
| `gcmt_moment_tensors` | `tipo_magnitud` | `string` | — | — |
| `gcmt_moment_tensors` | `url_evento` | `string (uri)` | — | — |
