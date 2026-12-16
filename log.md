# Registro de Curación

## 2026-12-12

- **Migración a ODKN v0.4 sobre OKF v0.3 (`antigravity/odkn-v0.4`):** Migrado el repositorio desde el formato previo en `knowledge/` hacia un paquete autoexplicativo completo conforme a OKF v0.3 y ODKN v0.4 en la raíz del repositorio (`index.md`, `log.md`).
- **Plano 0 — Contratos y distribuciones tabulares:** Consolidados los paquetes Frictionless Data Package (`data/datapackage.yaml`, `classifications/datapackage.yaml`) y los Table Schema (`data/sismology.schema.json`, `classifications/profundidad_focal_categorias.schema.json`, `classifications/departamentos_bolivia.schema.json`) junto con las distribuciones verificadas (`data/sismology.csv`, `data/sismology.parquet`, `classifications/profundidad_focal_categorias.csv`, `classifications/departamentos_bolivia.csv`).
- **Plano 1 — Grafo de conocimiento y computaciones:** Publicados el concepto principal de datos (`datasets/sismologia_bolivia.md`), los conceptos SKOS de dominio (`concepts/`), las clasificaciones controladas (`classifications/`), cinco variables Contract-First DRY enlazadas al contrato físico (`variables/`), dos reglas metodológicas y de calidad (`rules/`) y dos consultas DuckDB reproducibles (`computations/`).
- **Plano 2 — Descriptores de acceso, políticas y seguimiento de deriva:** Agregados `.odkn/access/datasets/sismologia_bolivia.access.json`, `.odkn/policy/datasets/sismologia_bolivia.policy.json` y soporte para el registro de deriva en `.odkn/drift/`, junto con la actualización de flujos de extracción y validación continua en CI.
