# Variables

* [Identificador de Evento de Agencia (`evento_id_agencia`)](evento_id_agencia.md) - Clave primaria opaca asignada por Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436) para trazar y atribuir cada evento en cruces multiagencia.
* [Fecha y Hora de Origen UTC (`fecha_hora_utc`)](fecha_hora_utc.md) - Marca temporal de origen en UTC (YYYY-MM-DD HH:MM:SS) utilizada como eje de sincronización y triangulación multiagencia en Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436).
* [Magnitud Sísmica (`magnitud`)](magnitud.md) - Magnitud sísmica preferida reportada por Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436), acompañada por su escala explícita en `tipo_magnitud`.
* [Profundidad Focal (`profundidad_km`)](profundidad_km.md) - Profundidad hipocentral en kilómetros reportada por Centro Sismológico Nacional (CSN) — Universidad de Chile (vía Zenodo DOI 10.5281/zenodo.13146436) (positiva hacia abajo).

## Schema Index

| Resource | Column | Type | Local Variable | Relation |
| :--- | :--- | :--- | :--- | :--- |
| `fdsn_events` | `agencia_codigo` | `string` | — | — |
| `fdsn_events` | `atribucion_texto` | `string` | — | — |
| `fdsn_events` | `autor_solucion` | `string` | — | — |
| `fdsn_events` | `capturado_en` | `string` | — | — |
| `fdsn_events` | `catalogo_origen` | `string` | — | — |
| `fdsn_events` | `contribuyente_original` | `string` | — | — |
| `fdsn_events` | `evento_id_agencia` | `string` | [evento_id_agencia.md](evento_id_agencia.md) | — |
| `fdsn_events` | `fecha_hora_utc` | `datetime (%Y-%m-%d %H:%M:%S)` | [fecha_hora_utc.md](fecha_hora_utc.md) | — |
| `fdsn_events` | `id_contribuyente` | `string` | — | — |
| `fdsn_events` | `latitud` | `number` | — | — |
| `fdsn_events` | `licencia_origen` | `string` | — | — |
| `fdsn_events` | `longitud` | `number` | — | — |
| `fdsn_events` | `magnitud` | `number` | [magnitud.md](magnitud.md) | — |
| `fdsn_events` | `profundidad_km` | `number` | [profundidad_km.md](profundidad_km.md) | — |
| `fdsn_events` | `region_texto` | `string` | — | — |
| `fdsn_events` | `tipo_evento` | `string` | — | — |
| `fdsn_events` | `tipo_magnitud` | `string` | — | — |
| `fdsn_events` | `url_evento` | `string (uri)` | — | — |
