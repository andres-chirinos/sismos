# Sismología de Bolivia y Cuadrante Andino-Amazónico — Catálogo Multi-Bundle ODKN v0.4

[![Validate ODKN Bundle](https://github.com/andres-chirinos/sismos/actions/workflows/validate-odkn.yml/badge.svg)](https://github.com/andres-chirinos/sismos/actions/workflows/validate-odkn.yml)
[![Sync Open Seismic Sources & Consolidate](https://github.com/andres-chirinos/sismos/actions/workflows/update-open-sources.yml/badge.svg)](https://github.com/andres-chirinos/sismos/actions/workflows/update-open-sources.yml)
[![Update Sismología Bolivia (Suspendido)](https://github.com/andres-chirinos/sismos/actions/workflows/update-sismos.yml/badge.svg)](https://github.com/andres-chirinos/sismos/actions/workflows/update-sismos.yml)
[![ODKN v0.4 / OKF v0.3](https://img.shields.io/badge/ODKN-v0.4%20%2F%20OKF%20v0.3-blue)](https://github.com/andres-chirinos/odkn)
[![Licencia: CC-BY-4.0 / CC0-1.0](https://img.shields.io/badge/License-CC--BY--4.0%20%7C%20CC0--1.0-green.svg)](https://creativecommons.org/licenses/by/4.0/)

Repositorio **monorepo multi-bundle** en formato **[ODKN v0.4 / OKF v0.3](https://github.com/andres-chirinos/odkn)** que organiza **9 paquetes de conocimiento autónomos** bajo `bundles/` —8 bundles fuente independientes (internacionales, regionales y nacional) más 1 bundle maestro consolidado— para la **triangulación, deduplicación y atribución sísmica** en el cuadrante ampliado cercano a Bolivia (**`[-75.0, -28.0, -52.0, -5.0]`**, `2009–presente`).

Cada carpeta dentro de `bundles/` es un paquete ODKN v0.4 autocontenido (con su propio `index.md`, `data/datapackage.yaml`, esquemas Frictionless v2, lado semántico `datasets/` / `variables/` / `rules/`, sidecars `.odkn/{access,policy,drift}` y validación determinística independiente con `odkn pack` y `odkn validate`). El registro maestro de paquetes reside en [`bundles.yaml`](bundles.yaml).

---

## Aviso Legal: Suspensión de Extracción Automatizada al Observatorio San Calixto (`bundles/osc`)

En respeto a los Términos y Condiciones de Uso de `https://osc.org.bo/terminos-y-condiciones-de-uso/` (actualizados el **`2026-12-21`**, secciones **§3** y **§5**), que prohíben la extracción automatizada de datos sin permiso previo por escrito y protegen los *helicorders* como propiedad intelectual institucional:

- **La extracción automatizada contra `osc.org.bo` está suspendida desde `2026-12-24`.**
- El workflow [`.github/workflows/update-sismos.yml`](.github/workflows/update-sismos.yml) no tiene `schedule:` y opera en modo *fail-closed* (`confirm_osc_written_permission=true`), al igual que `obs_san_calixto_extract.py` (`--confirm-osc-authorization`), exigiendo autorización previa por escrito de `osc@osc.org.bo`.
- [`bundles/osc/`](bundles/osc/index.md) conserva íntegra la línea base histórica congelada Joomla (`sismology_historica`, `4,777` filas) y la instantánea del portal WordPress v2 (`sismology` `4,812`, `sismology_preliminar` `44`, `estaciones_sismicas` `17`, `registros_helicorders` `137`, `publicaciones_osc` `214`, `glosario_sismico` `72`), **sin binarios PDF ni GIF en Git** y con atribución íntegra al OSC.
- El workflow programado [`.github/workflows/update-open-sources.yml`](.github/workflows/update-open-sources.yml) sincroniza **exclusivamente las fuentes abiertas FDSNWS / bulk** (`usgs`, `emsc`, `gfz`, `usp_br`, `isc`, `gcmt`) y reconstruye `bundles/consolidado/`, **verificando explícitamente en CI que ningún archivo de `bundles/osc/` sea modificado**.

---

## Catálogo de Bundles ODKN v0.4 (`bundles.yaml`)

| Bundle | Institución / Origen | Ámbito | Eventos (`2009–2026`) | Licencia | Estado de extracción | Tamaño `odkn pack` |
| :--- | :--- | :--- | ---: | :--- | :--- | ---: |
| [`bundles/osc`](bundles/osc/index.md) | **Observatorio San Calixto (OSC)** | Nacional (Bolivia) | `4,814` (`4,805` en cuadrante) + 6 catálogos | `CC-BY-4.0` | **Suspendida** (solo manual autorizado) | `6.00 MiB` |
| [`bundles/usgs`](bundles/usgs/index.md) | **USGS ComCat** (U.S. Geological Survey) | EE. UU. / Global | `11,203` | `CC0-1.0` | Activa (`FDSNWS`, 2×/día) | `4.07 MiB` |
| [`bundles/emsc`](bundles/emsc/index.md) | **EMSC / CSEM** (SeismicPortal) | Europa / Global + `CSN`, `IGP`, `INPRES` | `41,220` | `CC-BY-4.0` | Activa (`FDSNWS`, 2×/día) | `13.90 MiB` |
| [`bundles/gfz`](bundles/gfz/index.md) | **GFZ GEOFON + IPOC `CX`** | Alemania / Andes Centrales | `5,783` | `CC-BY-4.0` | Activa (`FDSNWS`, 2×/día) | `1.89 MiB` |
| [`bundles/usp_br`](bundles/usp_br/index.md) | **USP IAG / RSBR** | Brasil / Cuenca Amazónica | `6,807` | `CC-BY-4.0` | Activa (`FDSNWS`, 2×/día) | `2.41 MiB` |
| [`bundles/isc`](bundles/isc/index.md) | **ISC Bulletin** (International Seismological Centre) | Reino Unido / Revisado Global | `19,120` | `CC-BY-4.0` | Activa (`FDSNWS`, 2×/día) | `7.47 MiB` |
| [`bundles/gcmt`](bundles/gcmt/index.md) | **Global CMT Project** (Lamont-Doherty) | Global (`Mw` + planos nodales) | `995` | `CC-BY-4.0` | Activa (`.ndk` bulk, 2×/día) | `0.42 MiB` |
| [`bundles/csn_cl`](bundles/csn_cl/index.md) | **CSN Chile Relocalizado** ([Zenodo 13146436](https://zenodo.org/records/13146436)) | Chile / Frontera Andina (`2009–2020`) | `22,211` | `CC-BY-4.0` | Snapshot científico congelado | `9.85 MiB` |
| **[`bundles/consolidado`](bundles/consolidado/index.md)** | **Catálogo Maestro Consolidado y Triangulado** | **Unión deduplicada de los 8 bundles** | **`56,777` únicos (`112,144` enlaces)** | **`CC-BY-4.0`** | **Derivado automático (`pipelines/consolidate.py`)** | **`41.20 MiB`** |

### Cobertura Regional Indirecta (Perú y Argentina)

- **IGP Perú (`LIM`):** el recurso principal en `catalogo.datosabiertos.gob.pe` (`catalogo1960_2023.xlsx`) devolvió `HTTP 404` y licencia no especificada durante la auditoría de `2026-12-24`. Sus reportes sísmicos siguen integrados y atribuidos a través de `bundles/emsc` y `bundles/isc` (**`1,832` eventos** identificados en `subagencias_contribuyentes`).
- **INPRES Argentina (`SJA`):** sin endpoint FDSNWS público verificado; sus reportes regionales están integrados y atribuidos vía `bundles/emsc` y `bundles/isc` (**`896` eventos** identificados en `subagencias_contribuyentes`).
- **CSN Chile (`CSN`/`GUC`):** además del catálogo relocalizado `bundles/csn_cl` (`22,211` eventos, `2009–2020`), las detecciones recientes `2020–2026` se preservan a través de `bundles/emsc` y `bundles/isc` (**`37,002` eventos** en total con participación `CSN`/`GUC`).

---

## Resultados de Consolidación, Triangulación y Atribución (`bundles/consolidado`)

El motor determinístico [`pipelines/consolidate.py`](pipelines/consolidate.py) lee los `8` bundles fuente dentro de `[-75.0, -28.0, -52.0, -5.0]` (`112,144` registros fuente) y genera:

1. **[`sismos_consolidado.{csv,parquet}`](bundles/consolidado/datasets/sismos_consolidado.md):** **`56,777` eventos físicos únicos** (`2009-01-01` a `2026-12-24`):
   - **`25,162` eventos** dentro del bounding box nacional de Bolivia (`[-69.64, -22.90, -57.45, -9.67]`).
   - **`27,770` eventos (`48.9%`)** triangulados por **`>= 2` agencias**, **`12,716`** por **`>= 3`**, **`7,541`** por **`>= 4`**, hasta **`8/8` agencias** concordantes en un mismo evento.
   - **`2,619` de los `4,779` eventos únicos del OSC (`54.8%`)** confirmados y triangulados por al menos una agencia internacional o regional adicional.
   - **`995` eventos** enriquecidos con tensor de momento `Mw` y planos nodales (`strike_1`, `dip_1`, `rake_1`) de Global CMT.
   - Solución preferida jerárquica (**hipocentro:** `ISC > CSN reloc > OSC > USGS > GFZ > EMSC > USP-BR > GCMT`; **magnitud:** `GCMT Mw > GFZ > USGS > ISC > OSC > CSN > EMSC > USP-BR`) más consenso aritmético y dispersión epistémica (`std_latitud`, `std_longitud`, `std_profundidad_km`, `std_magnitud`, `max_distancia_epicentral_km`).
2. **[`sismos_fuentes_enlace.{csv,parquet}`](bundles/consolidado/datasets/sismos_fuentes_enlace.md):** tabla puente 1:N con los **`112,144` registros originales**, discrepancia temporal y distancia Haversine respecto al consenso, banderas de solución preferida, subagencia contribuyente y licencia SPDX.
3. **[`classifications/agencias_atribucion.csv`](bundles/consolidado/classifications/agencias_atribucion.md):** tabla controlada en 3FN (`8` agencias) con nombre institucional, licencia SPDX, estado de extracción, plantilla URI oficial por evento y cadena de atribución obligatoria.

Consulte la metodología completa de asociación espacio-temporal (barrido temporal `O(N log N)` + *Union-Find* con guarda de diámetro de `45 s`, distancia Haversine `<= 75 km`, tolerancias de profundidad/magnitud y prevención de colapso de réplicas) en [`bundles/consolidado/rules/metodologia_consolidacion_y_atribucion.md`](bundles/consolidado/rules/metodologia_consolidacion_y_atribucion.md).

---

## Estructura del Repositorio

```text
├── bundles.yaml                                 # Manifiesto raíz de los 9 bundles ODKN v0.4
├── README.md                                    # Esta guía del catálogo multi-bundle
├── bundles/
│   ├── osc/                                     # Bundle ODKN v0.4: Observatorio San Calixto (7 datasets, 77 conceptos, automatización suspendida)
│   ├── usgs/                                    # Bundle ODKN v0.4: USGS ComCat (CC0-1.0)
│   ├── emsc/                                    # Bundle ODKN v0.4: EMSC / CSEM SeismicPortal (CC-BY-4.0)
│   ├── gfz/                                     # Bundle ODKN v0.4: GFZ GEOFON + IPOC CX (CC-BY-4.0)
│   ├── usp_br/                                  # Bundle ODKN v0.4: USP IAG / RSBR Brasil (CC-BY-4.0)
│   ├── isc/                                     # Bundle ODKN v0.4: ISC Bulletin (CC-BY-4.0)
│   ├── gcmt/                                    # Bundle ODKN v0.4: Global CMT Moment Tensors (CC-BY-4.0)
│   ├── csn_cl/                                  # Bundle ODKN v0.4: CSN Chile Relocalizado Zenodo 13146436 (CC-BY-4.0)
│   └── consolidado/                             # Bundle maestro ODKN v0.4: sismos_consolidado + sismos_fuentes_enlace + agencias_atribucion
├── pipelines/
│   ├── odkn_bundle_builder.py                   # Constructor determinístico ODKN v0.4 para bundles de fuentes abiertas
│   ├── extract_open_sources.py                  # Extractor CLI (incremental / full-refresh) para fuentes abiertas FDSNWS / bulk
│   └── consolidate.py                           # Motor determinístico de triangulación, deduplicación y atribución multiagencia
├── obs_san_calixto_extract.py                   # Extractor OSC con compuerta fail-closed --confirm-osc-authorization
├── .github/workflows/
│   ├── validate-odkn.yml                        # CI: Gates 1–5 determinísticos sobre los 9 bundles de bundles.yaml
│   ├── update-open-sources.yml                  # CI programado (2×/día): sincroniza solo fuentes abiertas + consolida (nunca toca bundles/osc)
│   └── update-sismos.yml                        # CI manual OSC (cron eliminado; requiere confirm_osc_written_permission=true)
└── requirements.txt                             # Dependencias Python 3.12+
```

---

## Inicio Rápido

### 1. Consultar el Catálogo Consolidado y Atribución en DuckDB

```sql
-- Eventos triangulados por >= 3 agencias dentro del recuadro de Bolivia con mecanismo focal GCMT
SELECT
  evento_consolidado_id,
  fecha_hora_utc,
  region_referencia,
  latitud_preferida,
  longitud_preferida,
  profundidad_preferida_km,
  magnitud_preferida,
  tipo_magnitud_preferida,
  mw_gcmt,
  n_fuentes,
  fuentes_lista,
  max_distancia_epicentral_km,
  atribucion_fuentes
FROM read_parquet('bundles/consolidado/data/sismos_consolidado.parquet')
WHERE en_bolivia_bbox
  AND n_fuentes >= 3
  AND mw_gcmt IS NOT NULL
ORDER BY fecha_hora_utc DESC
LIMIT 20;
```

```sql
-- Auditar todas las fuentes y su cita institucional completa (3FN) para un evento
SELECT
  e.evento_consolidado_id,
  e.agencia_codigo,
  e.evento_id_agencia,
  e.contribuyente_original,
  e.distancia_consenso_km,
  e.es_hipocentro_preferido,
  e.es_magnitud_preferida,
  a.licencia_spdx,
  REPLACE(a.url_evento_plantilla, '{evento_id_agencia}', e.evento_id_agencia) AS url_oficial,
  a.atribucion_oficial
FROM read_parquet('bundles/consolidado/data/sismos_fuentes_enlace.parquet') e
JOIN read_csv_auto('bundles/consolidado/classifications/agencias_atribucion.csv') a
  USING (agencia_codigo)
LIMIT 20;
```

### 2. Actualizar Fuentes Abiertas y Re-consolidar Localmente

```bash
pip install -r requirements.txt

# Sincronización incremental de fuentes abiertas activas (nunca toca bundles/osc)
python3 pipelines/extract_open_sources.py --sources live --mode incremental

# Reconstruir bundles/consolidado/ (triangulación, deduplicación y atribución)
python3 pipelines/consolidate.py
```

### 3. Explorador Web Editorial (`dashboard/`)

El repositorio incluye un sitio web estático en **Astro 5 + Observable Plot + D3** (100 % *offline-first*, sin servidores de mapas externos) que lee los paquetes de `bundles/` en modo **solo lectura** hacia `dashboard/public/data/` (ignorado por Git) y ofrece cinco vistas públicas:

- **`Resumen`** (`/`): indicadores principales, evolución anual, coroplético departamental de Bolivia, distribución de magnitud/profundidad y eventos destacados.
- **`Mapa`** (`/mapa/`): cartografía histórica interactiva (`2009–2026`) con filtros por encuadre (`Región` / `Bolivia`), magnitud mínima, rango de años y profundidad, resaltando los **sismos importantes** con inspección multiagencia al hacer clic.
- **`Probabilidad`** (`/probabilidad/`): mapa espacial suavizado de recurrencia empírica de Poisson + Gutenberg-Richter (`M ≥ 4 / 5 / 6`, horizontes `1 / 5 / 10 / 30 años`, profundidad superficial vs. profunda) y tabla departamental de recurrencia.
- **`Territorio`** (`/territorio/`): perfiles por departamento, corte longitudinal oeste–este de la subducción de la placa de Nazca y red de 17 estaciones sísmicas.
- **`Datos`** (`/datos/`): explorador tabular filtrable/ordenable y descargas directas en CSV con atribución institucional.

```bash
# 1. Sincronizar datos en modo solo lectura (bundles/ -> dashboard/public/data/)
uv run --with pandas --with pyarrow --with numpy --with shapely python3 dashboard/scripts/sync_data.py

# 2. Instalar dependencias, compilar y verificar en Chromium
cd dashboard
npm ci
npm run build
npm run verify

# 3. Vista previa local
npm run preview
```

El workflow [`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml) compila y publica automáticamente el explorador en GitHub Pages junto con `bundles/` para resolver el `base_uri` canónico del catálogo.

### 4. Validar Todos los Bundles con los 5 Gates ODKN v0.4 / OKF v0.3

```bash
for b in bundles/osc bundles/usgs bundles/emsc bundles/gfz bundles/usp_br bundles/isc bundles/gcmt bundles/csn_cl bundles/consolidado; do
  python3 /ruta/a/odkn/skills/okf-generate/scripts/validate.py --strict "$b"
  odkn validate "$b" --strict --check-crosswalk --json
  odkn schema-index "$b" --check
  odkn verify "$b" --all --min-trust discovery --json
  odkn pack "$b" -o "/tmp/$(basename "$b").tar.gz"
  odkn validate "/tmp/$(basename "$b").tar.gz" --strict --check-crosswalk --json
done
```

---

## Licenciamiento y Atribución

Cada bundle preserva la licencia de origen en su `index.md`, `data/datapackage.yaml`, `rules/fuente_y_atribucion.md` y columna `licencia_origen`. Al reutilizar `bundles/consolidado/`, cite a las agencias involucradas según `classifications/agencias_atribucion.csv` y la columna `atribucion_fuentes` (`OSC Bolivia`, `USGS ComCat`, `EMSC/CSEM`, `GFZ GEOFON/IPOC`, `USP IAG/RSBR`, `ISC Bulletin DOI:10.31905/D808B830`, `Global CMT — Ekström et al. 2012` y `CSN Chile Zenodo 13146436`).
