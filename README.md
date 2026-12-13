---
type: Reference
title: "Sismología de Bolivia — Catálogo Oficial en Formato ODKN v0.4"
description: "Guía del repositorio, arquitectura de cuatro planos OKF v0.3 / ODKN v0.4, pipeline de extracción del Observatorio San Calixto y validación determinística."
tags:
  - sismologia
  - bolivia
  - odkn
  - okf
  - "TLP:CLEAR"
sources:
  - id: osc-portal
    resource: "https://www.osc.org.bo"
    title: "Observatorio San Calixto — Portal Oficial de Sismología"
  - id: odkn-spec
    resource: "https://github.com/andres-chirinos/odkn"
    title: "Open Data Knowledge Network (ODKN) Specification & Tooling"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-12T20:00:00Z"
---

# Sismología de Bolivia — Catálogo Oficial en Formato ODKN v0.4

[![Update Sismología Bolivia](https://github.com/andres-chirinos/sismos/actions/workflows/update-sismos.yml/badge.svg)](https://github.com/andres-chirinos/sismos/actions/workflows/update-sismos.yml)
[![Validate ODKN Bundle](https://github.com/andres-chirinos/sismos/actions/workflows/validate-odkn.yml/badge.svg)](https://github.com/andres-chirinos/sismos/actions/workflows/validate-odkn.yml)
[![ODKN v0.4 / OKF v0.3](https://img.shields.io/badge/ODKN-v0.4%20%2F%20OKF%20v0.3-blue)](https://github.com/andres-chirinos/odkn)
[![Licencia: CC-BY-4.0](https://img.shields.io/badge/License-CC--BY--4.0-green.svg)](https://creativecommons.org/licenses/by/4.0/)

Catálogo abierto y autoexplicativo de eventos sísmicos registrados en Bolivia por el **[Observatorio San Calixto (OSC)](https://www.osc.org.bo)**, entidad oficial de monitoreo sismológico del país.[^osc-portal] El repositorio está estructurado como un paquete de conocimiento y datos conformante con **ODKN v0.4** (*Open Data Knowledge Network*) sobre **OKF v0.3** (*Open Knowledge Format*), integrando contratos legibles por máquina, grafo semántico, sidecars de acceso/política/deriva, pipeline autónoma de actualización y validación determinística en CI.[^odkn-spec]

---

## Arquitectura de Cuatro Planos (ODKN v0.4 sobre OKF v0.3)

El paquete adopta el modelo operativo en cuatro planos definido por la metodología ODKN v0.4[^odkn-spec] y el principio **Contract-First DRY** (cero duplicación de esquemas físicos en Markdown):

- **Plano 0 — Contratos legibles por máquina y activos tabulares (`data/`, `classifications/`):** Contiene los datos reales ([`data/sismology.csv`](data/sismology.csv), [`data/sismology.parquet`](data/sismology.parquet)), su contrato Frictionless Data Package ([`data/datapackage.yaml`](data/datapackage.yaml)), el Table Schema normativo ([`data/sismology.schema.json`](data/sismology.schema.json)) y las tablas de clasificación controlada en `classifications/`.
- **Plano 1 — Grafo semántico OKF v0.3 (`index.md`, `datasets/`, `concepts/`, `classifications/`, `variables/`, `computations/`, `rules/`, `log.md`):** Documenta semántica de dominio, variables enlazadas al contrato vía `resource:`, regímenes metodológicos, consultas DuckDB sancionadas y bitácora de curación.
- **Plano 2 — Sidecars ODKN v0.4 (`.odkn/`):** Separa descriptores de acceso (`.odkn/access/`), sugerencias de gobernanza y guardrails TLP (`.odkn/policy/`), perfiles de deriva (`.odkn/drift/`) y atestaciones criptográficas Ed25519 DSSE (`.odkn/attestations/`). Conforme a los ADR D10/D14, la validación y el perfilado automatizado nunca mutan `verified[]` ni archivos `.md` firmados.[^odkn-spec]
- **Plano 3 — Empaquetado offline determinístico:** Permite empaquetar, verificar y servir el bundle 100% offline mediante `odkn pack`, `odkn verify` y `odkn mcp serve`.[^odkn-spec]

---

## Estructura del Repositorio

```text
├── index.md                                    # Catálogo raíz OKF v0.3 + configuración x-odkn
├── log.md                                      # Bitácora cronológica de curación (sin frontmatter)
├── README.md                                   # Esta guía (concepto OKF type: Reference)
├── .gitattributes                              # Finales de línea LF obligatorios (* text=auto eol=lf)
├── data/                                       # Plano 0: datos y contratos Frictionless v2
│   ├── sismology.csv                           # Distribución tabular UTF-8 del catálogo sísmico
│   ├── sismology.parquet                       # Distribución columnar tipada (Arrow/Parquet)
│   ├── datapackage.yaml                        # Frictionless Data Package v2.0
│   └── sismology.schema.json                   # Frictionless Table Schema v2 (fuente única de esquema)
├── datasets/                                   # Plano 1: conceptos Dataset (ODKN Capa 1)
│   ├── index.md
│   └── sismologia_bolivia.md                   # Cobertura temporal (-04:00), SHA-256, linaje y relaciones
├── concepts/                                   # Plano 1: ontología sismológica (SKOS / Wikidata)
│   ├── index.md
│   ├── sismo.md
│   ├── escala_richter.md
│   └── profundidad_focal.md
├── classifications/                            # Plano 0 + 1: catálogos controlados (CSV + Table Schema + .md)
│   ├── index.md
│   ├── datapackage.yaml
│   ├── profundidad_focal_categorias.csv
│   ├── profundidad_focal_categorias.schema.json
│   ├── profundidad_focal_categorias.md
│   ├── departamentos_bolivia.csv
│   ├── departamentos_bolivia.schema.json
│   └── departamentos_bolivia.md
├── variables/                                  # Plano 1: semántica selectiva de columnas (Contract-First DRY)
│   ├── index.md                                # Índice sincronizado vía `odkn schema-index`
│   ├── magnitud.md
│   ├── profundidad.md
│   ├── region_base.md
│   ├── fecha_hora_registro.md
│   └── enlace_detalle.md
├── computations/                               # Plano 1: consultas DuckDB sancionadas (Attested Computation)
│   ├── index.md
│   ├── resumen_sismico_anual.md
│   └── filtro_sismos_bolivia.md
├── rules/                                      # Plano 1: reglas metodológicas y advertencias de calidad
│   ├── index.md
│   ├── regimenes_historicos_osc.md
│   └── deduplicacion_y_filtro_espacial.md
├── .odkn/                                      # Plano 2: sidecars ODKN v0.4
│   ├── access/datasets/sismologia_bolivia.access.json
│   ├── policy/datasets/sismologia_bolivia.policy.json
│   └── drift/                                  # Perfiles de deriva generados por `odkn profile`
├── .github/workflows/
│   ├── update-sismos.yml                       # Extracción incremental programada y sincronización ODKN
│   └── validate-odkn.yml                       # Compuertas CI determinísticas OKF v0.3 / ODKN v0.4
├── obs_san_calixto_extract.py                  # Extractor soberano y sincronizador `sync_odkn_metadata()`
└── requirements.txt                            # Dependencias Python 3.12+
```

---

## Contratos, Semántica y Reglas Analíticas

En cumplimiento de **Contract-First DRY**, este documento no duplica tablas físicas de columnas ni tipos. Consulte directamente las fuentes autoritativas dentro del paquete:

- **Esquema físico, tipos y restricciones:** [`data/sismology.schema.json`](data/sismology.schema.json) y [`data/datapackage.yaml`](data/datapackage.yaml).
- **Índice de variables y semántica de columnas:** [`variables/index.md`](variables/index.md) y [`datasets/sismologia_bolivia.md`](datasets/sismologia_bolivia.md).
- **Catálogo raíz y bitácora:** [`index.md`](index.md) y [`log.md`](log.md).
- **Regímenes históricos, deduplicación y filtro espacial:** [`rules/regimenes_historicos_osc.md`](rules/regimenes_historicos_osc.md) y [`rules/deduplicacion_y_filtro_espacial.md`](rules/deduplicacion_y_filtro_espacial.md).
- **Consultas DuckDB sancionadas:** [`computations/resumen_sismico_anual.md`](computations/resumen_sismico_anual.md) y [`computations/filtro_sismos_bolivia.md`](computations/filtro_sismos_bolivia.md).

---

## Inicio Rápido

### 1. Validación, Perfilado, Empaquetado y Servidor MCP (CLI ODKN)

Con la CLI `odkn` instalada desde el repositorio de especificación[^odkn-spec]:

```bash
# Validar conformidad ODKN v0.4 + crosswalks y enlaces de variables (modo estricto)
odkn validate . --strict --check-crosswalk

# Generar o refrescar perfiles de deriva en .odkn/drift/
odkn profile .

# Verificar sin conexión todos los conceptos bajo perfil de confianza discovery
odkn verify . --all --min-trust discovery

# Empaquetar una release offline determinística (.tar.gz)
odkn pack . -o sismos.tar.gz

# Exponer el bundle vía servidor MCP local por stdio (100% offline)
odkn mcp serve --bundle .
```

### 2. Lectura de Datos con Python (Pandas) y DuckDB

```python
import pandas as pd

# Lectura columnar eficiente desde Parquet
df = pd.read_parquet("data/sismology.parquet")

# Filtrar sismos perceptibles (magnitud >= 4.0) en La Paz
sismos_lp = df[(df["magnitud"] >= 4.0) & (df["region_base"].str.contains("La Paz", na=False))]
print(sismos_lp[["fecha_hora_registro", "magnitud", "profundidad", "region_base"]].head())
```

```python
import duckdb

# Consulta analítica directa sobre data/sismology.parquet
query = """
SELECT
    EXTRACT(YEAR FROM CAST(fecha_hora_registro AS TIMESTAMP)) AS anio,
    COUNT(*) AS total_sismos,
    ROUND(AVG(magnitud), 2) AS magnitud_promedio,
    ROUND(MAX(magnitud), 2) AS magnitud_maxima
FROM read_parquet('data/sismology.parquet')
WHERE fecha_hora_registro IS NOT NULL
GROUP BY anio
ORDER BY anio DESC;
"""
print(duckdb.query(query).df())
```

> Para series oficiales deduplicadas y filtradas al territorio boliviano, utilice las consultas reproducibles definidas en [`computations/resumen_sismico_anual.md`](computations/resumen_sismico_anual.md) y [`computations/filtro_sismos_bolivia.md`](computations/filtro_sismos_bolivia.md).

### 3. Ejecución del Pipeline de Extracción (`obs_san_calixto_extract.py`)

El script [`obs_san_calixto_extract.py`](obs_san_calixto_extract.py) extrae los boletines del portal del Observatorio San Calixto[^osc-portal], persiste `data/sismology.csv` y `data/sismology.parquet` y ejecuta `sync_odkn_metadata()` para actualizar de forma quirúrgica:

1. `x-odkn.coverage.temporal.start` y `end` en [`datasets/sismologia_bolivia.md`](datasets/sismologia_bolivia.md) con desplazamiento horario oficial de Bolivia (`-04:00`).
2. Los resúmenes `sha256` y `byte_size` de `data/sismology.csv`, `data/sismology.parquet`, `data/datapackage.yaml` y `data/sismology.schema.json`.
3. Los perfiles de deriva en `.odkn/drift/` invocando `odkn profile` cuando la CLI está disponible en `PATH` (sin modificar nunca `verified[]`, `stale_after` ni la prosa Markdown).

```bash
# Modo incremental (por defecto; corte anticipado tras 2 páginas conocidas)
python obs_san_calixto_extract.py --mode incremental --data-dir data --format csv,parquet

# Recorrido completo del archivo histórico del OSC
python obs_san_calixto_extract.py --mode full-refresh --data-dir data --format csv,parquet

# Ejecutar extracción sin actualizar metadatos ODKN
python obs_san_calixto_extract.py --mode incremental --no-metadata-update
```

---

## Automatización y Validación Continua (GitHub Actions)

- **[`.github/workflows/update-sismos.yml`](.github/workflows/update-sismos.yml):** Se ejecuta dos veces al día (`04:30` y `16:30` UTC) y bajo demanda (`workflow_dispatch`) en Python 3.12. Ejecuta la extracción incremental, refresca metadatos ODKN y realiza commit sobre `data/sismology.csv`, `data/sismology.parquet`, `datasets/sismologia_bolivia.md` y `.odkn/drift` cuando hay cambios.
- **[`.github/workflows/validate-odkn.yml`](.github/workflows/validate-odkn.yml):** Se ejecuta en cada `push` a `main`, `pull_request` y `workflow_dispatch`. Ejecuta de forma determinística `validate.py --strict .` (OKF v0.3), `odkn validate . --strict --check-crosswalk --json` (exigiendo salida exacta `[]`), `odkn schema-index . --check` y `odkn verify . --all --min-trust discovery --json`.[^odkn-spec]

---

## Referencias

[^osc-portal]: Observatorio San Calixto — Portal Oficial de Sismología (https://www.osc.org.bo).
[^odkn-spec]: Open Data Knowledge Network (ODKN) Specification & Tooling (https://github.com/andres-chirinos/odkn).
