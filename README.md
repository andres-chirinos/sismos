---
type: Reference
title: "Sismología de Bolivia — Catálogo Oficial en Formato ODKN v0.4"
description: "Guía del repositorio, arquitectura de cuatro planos OKF v0.3 / ODKN v0.4, siete catálogos del portal WordPress del Observatorio San Calixto (2009–2026), pipeline de extracción y validación determinística."
tags:
  - sismologia
  - bolivia
  - odkn
  - okf
  - "TLP:CLEAR"
sources:
  - id: osc-portal
    resource: "https://osc.org.bo/"
    title: "Observatorio San Calixto — Portal Oficial de Sismología (WordPress 2026)"
  - id: osc-terminos
    resource: "https://osc.org.bo/terminos-y-condiciones-de-uso/"
    title: "Observatorio San Calixto — Términos y Condiciones de Uso (2026-12-21)"
  - id: odkn-spec
    resource: "https://github.com/andres-chirinos/odkn"
    title: "Open Data Knowledge Network (ODKN) Specification & Tooling"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T20:15:00Z"
---

# Sismología de Bolivia — Catálogo Oficial en Formato ODKN v0.4

[![Update Sismología Bolivia](https://github.com/andres-chirinos/sismos/actions/workflows/update-sismos.yml/badge.svg)](https://github.com/andres-chirinos/sismos/actions/workflows/update-sismos.yml)
[![Validate ODKN Bundle](https://github.com/andres-chirinos/sismos/actions/workflows/validate-odkn.yml/badge.svg)](https://github.com/andres-chirinos/sismos/actions/workflows/validate-odkn.yml)
[![ODKN v0.4 / OKF v0.3](https://img.shields.io/badge/ODKN-v0.4%20%2F%20OKF%20v0.3-blue)](https://github.com/andres-chirinos/odkn)
[![Licencia: CC-BY-4.0](https://img.shields.io/badge/License-CC--BY--4.0-green.svg)](https://creativecommons.org/licenses/by/4.0/)

Paquete de conocimiento y datos abiertos sobre sismología en Bolivia elaborado a partir del portal oficial del **[Observatorio San Calixto (OSC)](https://osc.org.bo/)**.[^osc-portal] Está estructurado bajo **ODKN v0.4** (*Open Data Knowledge Network*) sobre **OKF v0.3** (*Open Knowledge Format*), integrando contratos legibles por máquina, grafo semántico completo, sidecars de acceso/política/deriva, pipeline incremental y validación determinística en CI.[^odkn-spec]

En diciembre de 2026, tras la migración del sitio web del OSC desde Joomla hacia WordPress, el repositorio se actualizó a **v2**: se congeló intacta la línea base histórica Joomla y se añadieron seis conjuntos activos en formato CSV + Parquet + Table Schema **sin almacenar binarios PDF ni GIF en Git**.

---

## Aviso de Atribución, Términos de Uso del OSC (`2026-12-21`) y Suspensión de Extracción Automatizada

Los Términos y Condiciones de Uso actualizados el `2026-12-21` en `https://osc.org.bo/terminos-y-condiciones-de-uso/`[^osc-terminos] prohíben en su sección **§3** el *scraping masivo no autorizado o extracción automatizada de datos sin permiso previo por escrito* e incluyen expresamente los *helicorders* bajo propiedad intelectual institucional en su sección **§5**.

- **Extracción automatizada suspendida desde `2026-12-24`:** se eliminó el `cron` programado en [`.github/workflows/update-sismos.yml`](.github/workflows/update-sismos.yml), se fijó `accrual_periodicity: null` en los datasets del OSC y se añadió una compuerta *fail-closed* (`confirm_osc_written_permission` en CI y `--confirm-osc-authorization` en `obs_san_calixto_extract.py`) que impide toda descarga automatizada sin permiso previo por escrito de `osc@osc.org.bo`.
- Este repositorio **siempre atribuye al Observatorio San Calixto** como fuente oficial y **no redistribuye archivos PDF ni imágenes GIF binarias**.
- **Continuidad abierta mediante federación multiagencia:** para seguimiento continuo y triangulación sísmica en el cuadrante cercano a Bolivia (`[-75.0, -28.0, -52.0, -5.0]`), consulte [`rules/federacion_fuentes_triangulacion_bolivia.md`](rules/federacion_fuentes_triangulacion_bolivia.md) y [`computations/triangulacion_multiagencia_bolivia.md`](computations/triangulacion_multiagencia_bolivia.md) (bundles ODKN hermanos sobre APIs abiertas FDSNWS / CC BY 4.0 / Dominio Público: USGS, EMSC, GFZ GEOFON, ISC, Global CMT, USP/RSBR Brasil, IGP Perú, CSN Chile e INPRES Argentina).

---

## Los 7 Datasets del Paquete

| Dataset | Estado | Filas actuales | Cobertura / Alcance |
| :--- | :--- | ---: | :--- |
| [`sismologia_bolivia_historica`](datasets/sismologia_bolivia_historica.md) | **Congelado** (Joomla `2b1b2d1`) | `4,777` | `ID=1..5602`, `2009-04-18` a `2026-12-21` (preserva `responsable`, `referencias`, `[5537, 5539]` y `4,529` filas `>= 3` dec). |
| [`sismologia_bolivia`](datasets/sismologia_bolivia.md) | Snapshot OSC (**automatización suspendida**) | `4,812` | `ID=1..5605`, UTC `2009-04-18` a `2026-12-23` (añade `intensidad_mm`, `fecha_hora_utc`, `68/68` informes FK y tildes reparadas). |
| [`sismologia_preliminar`](datasets/sismologia_preliminar.md) | Snapshot *append-only* (**automatización suspendida**) | `44` | `auto_bul` `ID=1..49` (huecos `[18,19,20,21,48]`), UTC `2026-08-20` a `2026-12-23`. |
| [`estaciones_sismicas`](datasets/estaciones_sismicas.md) | Snapshot (**automatización suspendida**) | `17` | Red permanente OSC con `6` prefijos FDSN `CHA_NET_LOC` (sin fotos binarias en Git). |
| [`registros_helicorders`](datasets/registros_helicorders.md) | Snapshot *append-only* (**automatización suspendida**) | `137` | Metadatos HTTP de GIF diarios (`2026-12-16` a `2026-12-24`, `22.75 MiB` en origen; `SOEV` sirve 9 días). |
| [`publicaciones_osc`](datasets/publicaciones_osc.md) | Snapshot (**automatización suspendida**) | `214` | PDFs sísmicos HTTP `200` (`478.63 MiB` en origen): `128` mensuales, `68` informes, `10` anuales, `4` especiales y `4` normativa/prevención (excluye `politicas_prevencion.pdf`). |
| [`glosario_sismico`](datasets/glosario_sismico.md) | Snapshot (**automatización suspendida**) | `72` | `17` pestañas alfabéticas de `/cultura/` (Tab `D`: `2` términos), reflejadas en `concepts/`. |

> **Nota sobre precisión de coordenadas:** En el nuevo portal WordPress **se preservan `3–4` decimales en el archivo `2009–2026-11`** (`4,562` filas en `sismology` activo y `4,529` en `sismology_historica`, incluidos `ID=367` y `ID=368` con 4 decimales en latitud: `-21.0489, -67.438`). La pérdida a `2` decimales ocurre principalmente en los eventos recientes de **diciembre de 2026** (`21` de `29` filas en `2026-12`, incluidos `ID>=5583`). Consulte [`rules/migracion_portal_wordpress_2026.md`](rules/migracion_portal_wordpress_2026.md).

---

## Arquitectura de Cuatro Planos (ODKN v0.4 sobre OKF v0.3)

- **Plano 0 — Contratos y distribuciones (`data/`, `classifications/`, `crosswalks/`):** `7` pares CSV + Parquet con `7` Table Schemas Frictionless v2 y [`data/datapackage.yaml`](data/datapackage.yaml), más `4` clasificaciones controladas y `1` crosswalk XKOS (`profundidad_70_300_a_osc_75_350`).
- **Plano 1 — Grafo semántico OKF v0.3:** [`index.md`](index.md), [`log.md`](log.md), `7` [`datasets/`](datasets/index.md), `77` conceptos en [`concepts/`](concepts/index.md) (`7` nucleares + los `72` términos del glosario A–Z, con `profundidad_focal` y `amenaza_sismica` fusionados), `13` [`variables/`](variables/index.md) Contract-First DRY, `5` [`rules/`](rules/index.md) y `5` [`computations/`](computations/index.md) DuckDB.
- **Plano 2 — Sidecars ODKN v0.4 (`.odkn/`):** `7` descriptores `.odkn/access/datasets/*.access.json` (`0.4`), `7` políticas `.odkn/policy/datasets/*.policy.json` (`0.3`, `authoritative: false`, `L0`, `TLP:CLEAR`) y perfiles de deriva `.odkn/drift/` generados por `odkn profile`.[^odkn-spec]
- **Plano 3 — Empaquetado offline determinístico:** Compatible con `odkn pack` (`< 2,000` archivos, `< 50 MiB`), `odkn verify` y `odkn mcp serve`.[^odkn-spec]

---

## Estructura del Repositorio

```text
├── index.md                                    # Catálogo raíz OKF v0.3 + configuración x-odkn
├── log.md                                      # Bitácora cronológica de curación (sin frontmatter)
├── README.md                                   # Esta guía (concepto OKF type: Reference)
├── .gitattributes                              # Finales de línea LF obligatorios (* text=auto eol=lf)
├── data/                                       # Plano 0: 7 datasets (CSV + Parquet + schema.json) + datapackage.yaml
├── datasets/                                   # Plano 1: 7 conceptos Dataset + index.md
├── concepts/                                   # Plano 1: 7 nucleares + glosario A–Z OSC (77 conceptos + index.md)
├── classifications/                            # Plano 0+1: 4 clasificaciones (departamentos, profundidad estándar, OSC 2026, tipos publicación)
├── crosswalks/                                 # Plano 0+1: profundidad_70_300_a_osc_75_350 (pesos geométricos de referencia)
├── variables/                                  # Plano 1: 13 variables Contract-First + Schema Index automático
├── computations/                               # Plano 1: 5 consultas DuckDB (unión 4,814, cruce preliminares, resumen anual, filtro Bolivia, triangulación multiagencia)
├── rules/                                      # Plano 1: 5 reglas (regímenes históricos, deduplicación, umbrales 2026, migración WP 2026, federación multiagencia)
├── .odkn/                                      # Plano 2: access/ (7), policy/ (7), drift/
├── .github/workflows/
│   ├── update-sismos.yml                       # Cron suspendido (2026-12-24); solo workflow_dispatch con confirmación explícita de permiso OSC
│   └── validate-odkn.yml                       # Compuertas CI determinísticas Gates 1–5
├── obs_san_calixto_extract.py                  # Extractor WordPress OSC (con compuerta --confirm-osc-authorization) y sync_odkn_metadata()
└── requirements.txt                            # Dependencias Python 3.12+
```

---

## Computaciones DuckDB Sancionadas

En cumplimiento de **Contract-First DRY**, este documento no duplica tablas de columnas ni SQL extenso. Ejecute las consultas reproducibles directamente desde `computations/`:

- **[`catalogo_sismico_unificado.md`](computations/catalogo_sismico_unificado.md):** `FULL OUTER JOIN` por `id_evento` entre `sismology_historica.parquet` (`4,777`) y `sismology.parquet` (`4,812`) -> **`4,814` registros únicos**, combinando precisión/atributos históricos y nuevos campos WordPress junto con ambas clasificaciones de profundidad focal.
- **[`cruce_preliminares_vs_validados.md`](computations/cruce_preliminares_vs_validados.md):** Emparejamiento espacio-temporal Haversine (`$ventana_segundos = 120`, `$radio_km = 50.0`) entre `sismology_preliminar.parquet` (`44`) y `sismology.parquet`, preservando explícitamente las filas preliminares sin coincidencia.
- **[`resumen_sismico_anual.md`](computations/resumen_sismico_anual.md):** Indicadores anuales deduplicados sobre el catálogo unificado bajo ambos esquemas de profundidad focal (`<70/70–<300/>=300` y `<=75/<=350/>350`).
- **[`filtro_sismos_bolivia.md`](computations/filtro_sismos_bolivia.md):** Subconjunto nacional deduplicado unido con `classifications/profundidad_focal_categorias.csv` y `classifications/profundidad_focal_osc_2026.csv`.
- **[`triangulacion_multiagencia_bolivia.md`](computations/triangulacion_multiagencia_bolivia.md):** Triangulación federada en DuckDB contra repositorios ODKN hermanos con esquema `fdsn_events` (`USGS`, `EMSC`, `GFZ`, `ISC`, `USP-BR`, `IGP-PE`, `CSN-CL`, `INPRES-AR`) sobre el cuadrante `[-75.0, -28.0, -52.0, -5.0]`.

---

## Inicio Rápido

### 1. Validación, Índice, Perfilado y Empaquetado (CLI ODKN)

```bash
# Gate 1: Validación estricta OKF v0.3
python3 /ruta/a/odkn/skills/okf-generate/scripts/validate.py --strict .

# Gate 2: Validación estricta ODKN v0.4 + crosswalks (salida exacta [])
odkn validate . --strict --check-crosswalk --json

# Gate 3: Verificar/regenerar variables/index.md
odkn schema-index . --check

# Gate 4: Perfilado de deriva y verificación offline (perfil discovery)
odkn profile . --json
odkn verify . --all --min-trust discovery --json

# Gate 5: Empaquetado determinístico (< 2,000 archivos, < 50 MiB)
odkn pack . -o /tmp/sismos_bundle.tar.gz
odkn validate /tmp/sismos_bundle.tar.gz --strict --check-crosswalk --json
```

### 2. Lectura Rápida con Python y DuckDB

```python
import duckdb

# Unión rápida de histórico Joomla + activo WordPress (4,814 registros por id_evento)
df = duckdb.query("""
SELECT
  COALESCE(h.id_evento, a.id_evento) AS id_evento,
  COALESCE(a.magnitud, h.magnitud) AS magnitud,
  COALESCE(h.latitud, a.latitud) AS latitud,
  COALESCE(h.longitud, a.longitud) AS longitud,
  a.intensidad_mm,
  h.responsable
FROM read_parquet('data/sismology_historica.parquet') h
FULL OUTER JOIN read_parquet('data/sismology.parquet') a
  ON h.id_evento = a.id_evento
""").df()
print(len(df), df.head(3))
```

### 3. Pipeline de Extracción (`obs_san_calixto_extract.py` — Solo con Autorización Escrita)

```bash
# Requiere confirmación explícita de permiso previo por escrito del OSC (osc@osc.org.bo)
python obs_san_calixto_extract.py --confirm-osc-authorization --mode incremental --datasets default --format csv,parquet
```

---

## Automatización y Validación Continua (GitHub Actions)

- **[`.github/workflows/update-sismos.yml`](.github/workflows/update-sismos.yml):** **Extracción programada (`cron`) suspendida desde `2026-12-24`** por los Términos de Uso del OSC (`2026-12-21`, `§3`/`§5`). Solo admite ejecución manual (`workflow_dispatch`) exigiendo `confirm_osc_written_permission: true`, y **nunca** modifica `sismology_historica.*` ni `datasets/sismologia_bolivia_historica.md`.
- **[`.github/workflows/validate-odkn.yml`](.github/workflows/validate-odkn.yml):** Ejecuta las **5 compuertas determinísticas** en cada `push` a `main`, `pull_request` y `workflow_dispatch`: `validate.py --strict`, `odkn validate --strict --check-crosswalk --json == []`, `odkn schema-index --check`, `odkn verify --all --min-trust discovery`, y `odkn pack` verificando `< 2,000` archivos, `< 50 MiB` y validación del tarball.[^odkn-spec]

---

## Registro en `datos-bo/bundles.yaml`

Entrada lista para federar este paquete en el catálogo maestro de DataMesh Bolivia:

```yaml
- id: sismos
  name: "Sismología de Bolivia — Observatorio San Calixto"
  repo: https://github.com/andres-chirinos/sismos.git
  branch: main
  subpath: "."
  okf_version: "0.3"
  odkn_version: "0.4"
  tlp_ceiling: "TLP:CLEAR"
  license: "CC-BY-4.0"
  description: "Catálogo sísmico histórico congelado (Joomla) y activo (WordPress), detecciones preliminares, estaciones, helicorders, publicaciones y glosario del Observatorio San Calixto (2009–2026)."
```

---

## Referencias

[^osc-portal]: Observatorio San Calixto (OSC) — Portal Oficial de Sismología (https://osc.org.bo/).
[^osc-terminos]: Observatorio San Calixto (OSC) — Términos y Condiciones de Uso, `§3` y `§5`, actualizado `2026-12-21` (https://osc.org.bo/terminos-y-condiciones-de-uso/).
[^odkn-spec]: Open Data Knowledge Network (ODKN) Specification & Tooling (https://github.com/andres-chirinos/odkn).
