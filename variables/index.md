# Variables

* [Magnitud (`magnitud`)](magnitud.md) - Definición semántica Contract-First de la magnitud sísmica reportada por el Observatorio San Calixto.
* [Profundidad (`profundidad`)](profundidad.md) - Definición semántica de la profundidad focal numérica y tratamiento de los registros históricos cualitativos.
* [Región Base (`region_base`)](region_base.md) - Denominación geográfica de los boletines OSC y pautas de normalización frente a departamentos de Bolivia.
* [Fecha y Hora de Registro (`fecha_hora_registro`)](fecha_hora_registro.md) - Marca temporal local (`America/La_Paz`) de ocurrencia del evento sísmico y caveats de cobertura longitudinal.
* [Enlace de Detalle (`enlace_detalle`)](enlace_detalle.md) - URL canónica del boletín individual del OSC y criterio de deduplicación física.

## Schema Index

| Resource | Column | Type | Local Variable | Relation |
| :--- | :--- | :--- | :--- | :--- |
| `departamentos_bolivia` | `code` | `string` | — | — |
| `departamentos_bolivia` | `label` | `string` | — | — |
| `departamentos_bolivia` | `notes` | `string` | — | — |
| `departamentos_bolivia` | `parent_code` | `string` | — | — |
| `departamentos_bolivia` | `valid_from` | `date` | — | — |
| `departamentos_bolivia` | `valid_to` | `date` | — | — |
| `profundidad_focal_categorias` | `code` | `string` | — | — |
| `profundidad_focal_categorias` | `label` | `string` | — | — |
| `profundidad_focal_categorias` | `notes` | `string` | — | — |
| `profundidad_focal_categorias` | `parent_code` | `string` | — | — |
| `profundidad_focal_categorias` | `valid_from` | `date` | — | — |
| `profundidad_focal_categorias` | `valid_to` | `date` | — | — |
| `sismology` | `distancia_epicentral` | `string` | — | — |
| `sismology` | `enlace_detalle` | `string (uri)` | [enlace_detalle.md](enlace_detalle.md) | — |
| `sismology` | `fecha_hora_registro` | `datetime (%Y-%m-%d %H:%M:%S)` | [fecha_hora_registro.md](fecha_hora_registro.md) | — |
| `sismology` | `fuente` | `string` | — | — |
| `sismology` | `latitud` | `number` | — | — |
| `sismology` | `longitud` | `number` | — | — |
| `sismology` | `magnitud` | `number` | [magnitud.md](magnitud.md) | — |
| `sismology` | `observaciones` | `string` | — | — |
| `sismology` | `profundidad` | `number` | [profundidad.md](profundidad.md) | `skos:closeMatch` -> `/classifications/profundidad_focal_categorias.md` |
| `sismology` | `referencias` | `string` | — | — |
| `sismology` | `region_base` | `string` | [region_base.md](region_base.md) | `skos:closeMatch` -> `/classifications/departamentos_bolivia.md` |
| `sismology` | `responsable` | `string` | — | — |
| `sismology_parquet` | `distancia_epicentral` | `string` | — | — |
| `sismology_parquet` | `enlace_detalle` | `string (uri)` | — | — |
| `sismology_parquet` | `fecha_hora_registro` | `datetime (%Y-%m-%d %H:%M:%S)` | — | — |
| `sismology_parquet` | `fuente` | `string` | — | — |
| `sismology_parquet` | `latitud` | `number` | — | — |
| `sismology_parquet` | `longitud` | `number` | — | — |
| `sismology_parquet` | `magnitud` | `number` | — | — |
| `sismology_parquet` | `observaciones` | `string` | — | — |
| `sismology_parquet` | `profundidad` | `number` | — | — |
| `sismology_parquet` | `referencias` | `string` | — | — |
| `sismology_parquet` | `region_base` | `string` | — | — |
| `sismology_parquet` | `responsable` | `string` | — | — |
