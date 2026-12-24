---
type: Rule
title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
description: "Documentación normativa del corte Joomla a WordPress del Observatorio San Calixto: diferencias de filas (4,814 en unión), campos agregados/retirados, precisión real de coordenadas, anomalías en vivo y términos de uso del 2026-12-21."
tags:
  - rule
  - migracion
  - wordpress-2026
  - osc-2026
  - "TLP:CLEAR"
sources:
  - id: osc-wp
    resource: "https://osc.org.bo/"
    title: "Observatorio San Calixto — Nuevo Portal WordPress"
  - id: osc-terminos
    resource: "https://osc.org.bo/terminos-y-condiciones-de-uso/"
    title: "Observatorio San Calixto — Términos y Condiciones de Uso (2026-12-21)"
  - id: src-historica
    resource: "/datasets/sismologia_bolivia_historica.md"
    title: "Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)"
  - id: src-activa
    resource: "/datasets/sismologia_bolivia.md"
    title: "Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)"
  - id: src-umbrales
    resource: "/rules/cambio_umbrales_profundidad_osc_2026.md"
    title: "Cambio de Umbrales de Profundidad Focal del Portal OSC 2026"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismologia_bolivia_historica.md
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /datasets/sismologia_preliminar.md
    - predicate: skos:related
      path: /datasets/estaciones_sismicas.md
    - predicate: skos:related
      path: /datasets/registros_helicorders.md
    - predicate: skos:related
      path: /datasets/publicaciones_osc.md
    - predicate: skos:related
      path: /datasets/glosario_sismico.md
    - predicate: skos:related
      path: /rules/cambio_umbrales_profundidad_osc_2026.md
---

# Migración del Portal Joomla a WordPress OSC (diciembre de 2026)

En diciembre de 2026 el Observatorio San Calixto (OSC) reemplazó su plataforma histórica Joomla (`https://www.osc.org.bo/index.php?...`) por un portal WordPress (`https://osc.org.bo/`, `gmt_offset: -4`, tema Kadence y plugins propios).[^osc-wp] Esta regla registra todas las diferencias estructurales, empíricas y legales verificadas durante la migración del paquete `andres-chirinos/sismos` a v2.

## 1. Corte de plataforma y rutas heredadas

- Las rutas paginadas antiguas (`/index.php/es/?_pagi_pg=1`) redirigen a `/es/?_pagi_pg=1` con respuesta `HTTP 404`.
- Las URLs de detalle Joomla (`/index.php?option=com_content&view=article&id=50&ID=<N>`) redirigen a la portada ignorando el parámetro `ID=`; se preservan exclusivamente como referencia histórica en `enlace_detalle_legado`.
- La extracción activa utiliza el endpoint AJAX `POST /wp-admin/admin-ajax.php` (`action=osc_mapa_datos`, autenticado con el nonce `osc_ajax` de `/sismicidad/`) como manifiesto masivo de IDs y detección rápida de cambios, seguido de la descarga estructurada de `/detalle-sismo/?ID=<N>`.

## 2. Conciliación entre `sismology_historica` (`4,777`) y `sismology` activo (`4,812`)

| Concepto | Cantidad | Detalle verificado |
| :--- | ---: | :--- |
| Registros en ambos catálogos (`ambos`) | `4,775` | `enlace_detalle_legado` poblado en el `100%` de estas filas. |
| Solo en histórica congelada (`solo_historica`) | `2` | Eventos retirados en el portal vivo: **`ID=5537`** (`2026-11-14`, `M 5.0`, Prov. Aniceto Arce, Tarija) e **`ID=5539`** (`2026-11-16`, `M 5.0`, Prov. Franz Tamayo, La Paz). |
| Solo en activa WordPress (`solo_activa`) | `37` | `36` huecos antiguos recuperados (`ID <= 5602`: `95, 324, 372, 689, 725, 766, 767, 811, 813, 814, 816, 956, 1018, 1023, 1439, 1615, 1672, 1822, 2086, 2156, 2171, 2178, 2570, 2799, 2956, 3289, 3508, 3660, 3661, 3687, 3703, 4223, 4848, 4881, 4962, 5050`) + `1` evento nuevo (`ID=5605`, `2026-12-23`). |
| Unión total por `id_evento` | **`4,814`** | Materializada por [Catálogo Sísmico Unificado](../computations/catalogo_sismico_unificado.md) (`4,795` eventos físicos únicos tras deduplicación). |

[^src-historica][^src-activa]

## 3. Cambios de columnas, codificación y precisión de coordenadas

- **Campos retirados en WordPress (preservados solo en `sismology_historica`):** `responsable` (`4,772` filas pobladas) y `referencias` (`1,781` filas pobladas).
- **Campos añadidos en WordPress:** `intensidad_mm`, `fecha_hora_utc` (hora UTC explícita), `informe_sismico_id` (`68` enlaces verificados `68/68` contra `publicaciones_osc`) y `capturado_en`.
- **Reparación retroactiva de tildes y prefijos:** `3,386` de las `4,775` filas superpuestas presentan mejoras en `region_base` (restauración de tildes y `ñ`, por ejemplo `Potos` -> `Potosí`, `uflo de Chavez` -> `Ñuflo de Chavez`, y restauración del prefijo `Prov.`).
- **Diferencias en `magnitud` (`15` filas superpuestas):** Entre los `4,775` IDs compartidos, `15` difieren en `magnitud`: `12` registros de `2011–2014` cuya coma decimal estaba truncada en Joomla (`4.0/5.0/6.0`, p. ej. `ID=149: 6.0->6.7`, `ID=288: 5.0->5.4`) y reparada en WordPress (`Magnitud original: X,Y (Neic/Ml)`), más `3` revisiones de `2026` (`ID=5337: 4.2->4.0`, `ID=5448: 3.5->4.2`, `ID=5460: 4.0->4.2`). La consulta unificada selecciona el valor activo corregido mediante `COALESCE(a.magnitud, h.magnitud)`.
- **Mojibake `Ã` de origen y guiones blandos `\u00AD`:** El portal WordPress conserva `51` incidencias de mojibake UTF-8/Latin-1 con `Ã` en `sismology` activo (`2` en `region_base`: `ID=2636` y `ID=2816`; `16` en `distancia_epicentral`; `33` en `observaciones`) y `4` en `distancia_epicentral` de `sismology_historica` congelado (`ID=5348, 5384, 5400, 5410`), que se preservan fielmente sin reescribir texto editorial. En cambio, los `279` guiones blandos invisibles `\u00AD` emitidos por WordPress (`276` en `region_base` y `3` en `observaciones`, que fragmentaban `10` provincias de Potosí en `GROUP BY`) fueron eliminados en `sismology` activo y añadidos a `_IPI_CHARS_RE` en `sanitize_ipi_text()`.
- **Normalización `ucwords` de `intensidad_mm`:** El portal WordPress capitaliza siglas y números romanos en forma heterogénea (`'No procesada': 4409`, `'Intensidad I': 151`, `'Mm': 84`, `'I M.M.': 24`, `'Intensidad I M.M.': 21`, `'Intensidad I.': 10`, `'Intensidad Iii': 10`, `'I-Ii M.M.': 10`, `'Ii-Iii Mm': 8`, `'Iii-Ivmm': 8`). Se conserva el texto literal sin alterar.
- **Discrepancia en vivo en `ID=5506`:** La ficha web `/detalle-sismo/?ID=5506` indica `2026-10-21 16:09:43` (`No procesada`), mientras que el resumen del informe PDF asociado (`informe_5506`) consigna `05:01:24 (local)` y `III - IV M.M.`.
- **Evaluación honesta de precisión de coordenadas:** Contrariamente a la hipótesis inicial de redondeo global a 2 decimales, el portal WordPress **preserva `3–4` decimales en el grueso del archivo `2009–2026-11`** (`4,562` filas en `sismology` activo y `4,529` en `sismology_historica` tienen `>= 3` decimales, incluidos `ID=367` y `ID=368` con latitud de 4 decimales: `-21.0489, -67.438`). El redondeo a `2` decimales afecta específicamente a la mayoría de los eventos recientes de **diciembre de 2026** (`21` de `29` filas en `2026-12`, incluyendo `ID>=5583` (con `ID=5584` y `ID=5592` fechados `2026-12-07` y `2026-12-08`)).
- **Geometría del *bounding box* y año local de frontera:** Al emplear un recuadro rectangular (`[-22.90, -9.67] × [-69.64, -57.45]`), `27` eventos con etiquetas extranjeras o fronterizas (Chile, Perú, Argentina, Brasil) caen geométricamente dentro del filtro. Además, `2` eventos de fin de año (`ID=1467`: `2017-12-31 23:13:07` local / `2018-01-01 03:13:07` UTC; `ID=1827`: `2018-12-31 23:58:39` local / `2019-01-01 03:58:39` UTC) asignan `anio` según hora local `-04:00`.

## 4. Nuevas secciones incorporadas como catálogos ODKN

1. **Detecciones preliminares (`auto_bul`):** `/detalle-auto/?ID=<N>` (`44` registros `ID=1..49`, huecos `[18, 19, 20, 21, 48]`), en modo *append-only* en `data/sismology_preliminar.*`.
2. **Estaciones y helicorders (`/helis/`):** `17` estaciones permanentes con **6 prefijos FDSN `CHA_NET_LOC` distintos** (`HNZ_BV_00`, `SHZ_BV_--`, `EHZ_BV_10`, `SHZ_GT_10`, `HHZ_BV_00`, `EHZ_BV_00`), y bitácora diaria *append-only* de metadatos GIF (`137` filas, `22.75 MiB`; `SOEV` sirve un noveno día `2026-12-16` fuera de la ventana estándar de 8 días). En `LPAZ`, la ficha institucional consigna `Milluni` mientras que el encabezado del GIF imprime `(Zongo)`.
3. **Publicaciones (`/documentacion/`, `/publicaciones/`, normativa y prevención):** `214` documentos sísmicos verificados con `HTTP 200` (`478.63 MiB`, sin binarios en Git). Se excluye deliberadamente `/prevencion/politicas_prevencion.pdf` por ser política institucional no sísmica. El boletín especial `2016` sobre evento sospechoso registra `2016-09-09` (encabezado/primera línea; errata `2017` en el cuerpo original).
4. **Glosario sísmico (`/cultura/`):** `72` términos en `17` pestañas alfabéticas (la pestaña `D` incluye dos términos: `distancia_epicentral` y `distribucion_de_poisson`), publicados tanto en tabla (`data/glosario_sismico.*`) como en archivos individuales en `concepts/`.
5. **Nuevos umbrales de profundidad en `/sismicidad/`:** Documentados en [Cambio de Umbrales de Profundidad Focal del Portal OSC 2026](cambio_umbrales_profundidad_osc_2026.md) y su crosswalk.[^src-umbrales]

## 5. Términos de Uso del OSC (`2026-12-21`) — Atribución y Permiso

Los Términos y Condiciones de Uso actualizados el `2026-12-21` en `https://osc.org.bo/terminos-y-condiciones-de-uso/`[^osc-terminos] establecen dos cláusulas relevantes para la gobernanza de este paquete:

- **Sección §3:** Prohíbe el *"scraping masivo no autorizado o extracción automatizada de datos sin permiso previo por escrito"*.
- **Sección §5:** Incluye expresamente los *helicorders* bajo propiedad intelectual del OSC, permitiendo la visualización personal/no comercial, la cita académica o periodística con atribución y la descarga sin alterar de boletines, informes y material de prevención, pero prohibiendo la alteración o reutilización comercial. El contacto oficial indicado en §1 es `osc@osc.org.bo` (§5 muestra `osc@wordpress.osc.org.bo`, aparente errata de staging).

En consecuencia, a partir del `2026-12-24` este repositorio **suspende la extracción automatizada programada** (`schedule`/`cron` eliminado de `.github/workflows/update-sismos.yml`, compuerta *fail-closed* `confirm_osc_written_permission` en GitHub Actions y bandera obligatoria `--confirm-osc-authorization` en `obs_san_calixto_extract.py`, `accrual_periodicity: null` en todos los datasets del OSC) hasta contar con permiso previo por escrito de `osc@osc.org.bo`. Asimismo, mantiene **cero binarios PDF/GIF redistribuidos** y prepara la federación hacia fuentes abiertas internacionales y regionales (USGS, EMSC, GFZ GEOFON, ISC, Global CMT, USP/RSBR Brasil, IGP Perú, CSN Chile e INPRES Argentina) conforme a [Federación de Fuentes Sísmicas Abiertas para Triangulación alrededor de Bolivia](federacion_fuentes_triangulacion_bolivia.md).

[^osc-wp]: Observatorio San Calixto (OSC), nuevo portal WordPress, https://osc.org.bo/.
[^osc-terminos]: Observatorio San Calixto (OSC), Términos y Condiciones de Uso (`§3` y `§5`, actualizado `2026-12-21`), https://osc.org.bo/terminos-y-condiciones-de-uso/.
[^src-historica]: Línea base histórica congelada Joomla en `/datasets/sismologia_bolivia_historica.md`.
[^src-activa]: Catálogo activo WordPress en `/datasets/sismologia_bolivia.md`.
[^src-umbrales]: Regla de transición de umbrales de profundidad en `/rules/cambio_umbrales_profundidad_osc_2026.md`.
