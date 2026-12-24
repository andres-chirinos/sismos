---
type: Rule
title: "Federación de Fuentes Sísmicas Abiertas para Triangulación alrededor de Bolivia"
description: "Regla normativa de interoperabilidad, licenciamiento y cuadrante espacial extendido ([-75.0, -28.0, -52.0, -5.0]) para repositorios ODKN v0.4 hermanos que triangulan sismos junto con este paquete."
tags:
  - rule
  - federacion
  - triangulacion
  - fdsnws
  - multiagencia
  - "TLP:CLEAR"
sources:
  - id: usgs-fdsn
    resource: "https://earthquake.usgs.gov/fdsnws/event/1/"
    title: "USGS Earthquake Hazards Program — FDSN Event Web Service (Public Domain)"
  - id: emsc-fdsn
    resource: "https://www.seismicportal.eu/fdsn-wsevent.html"
    title: "EMSC / CSEM SeismicPortal — FDSN Event Web Service (CC BY 4.0)"
  - id: gfz-geofon
    resource: "https://geofon.gfz.de/fdsnws/event/1/"
    title: "GFZ GEOFON — FDSN Event Web Service (CC BY 4.0)"
  - id: isc-fdsn
    resource: "https://www.fdsn.org/datacenters/detail/ISC/"
    title: "International Seismological Centre (ISC) — FDSN Event Web Service"
  - id: usp-fdsn
    resource: "https://www.fdsn.org/datacenters/detail/USP/"
    title: "Centro de Sismologia da USP / RSBR (Brasil) — FDSN Web Services"
  - id: gcmt-catalog
    resource: "https://www.globalcmt.org/CMTfiles.html"
    title: "Global Centroid Moment Tensor (GCMT) Catalog"
  - id: igp-datos-abiertos
    resource: "https://catalogo.datosabiertos.gob.pe/"
    title: "Plataforma Nacional de Datos Abiertos del Perú — Catálogo Sísmico IGP"
  - id: csn-zenodo
    resource: "https://zenodo.org/records/13146436"
    title: "Centro Sismológico Nacional (CSN, Chile) — Relocated Seismic Catalogue (Zenodo)"
  - id: src-migracion
    resource: "/rules/migracion_portal_wordpress_2026.md"
    title: "Migración del Portal Joomla a WordPress OSC (diciembre de 2026)"
generated:
  by: "antigravity/odkn-v0.4"
  at: "2026-12-24T22:15:00Z"
x-odkn:
  relations:
    - predicate: skos:related
      path: /datasets/sismologia_bolivia.md
    - predicate: skos:related
      path: /datasets/sismologia_bolivia_historica.md
    - predicate: skos:related
      path: /rules/migracion_portal_wordpress_2026.md
    - predicate: skos:related
      path: /rules/deduplicacion_y_filtro_espacial.md
---

# Federación de Fuentes Sísmicas Abiertas para Triangulación alrededor de Bolivia

Tras la suspensión de la extracción automatizada sobre `osc.org.bo` (`2026-12-24`) en respeto a sus Términos de Uso del `2026-12-21`,[^src-migracion] este repositorio opera como **nodo base de referencia histórica de Bolivia** dentro de una federación de paquetes **ODKN v0.4 hermanos** (*sibling bundles* en `bundles.yaml`), cada uno dedicado a una agencia sísmica internacional o regional con acceso programático abierto y verificable.

## 1. Cuadrante Espacial Extendido de Triangulación

Mientras Bolivia ocupa el recuadro nacional `[-69.64, -22.90, -57.45, -9.67]`, más del `75%` de la actividad sísmica boliviana se concentra en la franja andina suroccidental y en las fronteras con **Chile, Perú, Argentina y Brasil** (losa de Nazca subducida y cuencas del Pantanal/Chaco). Todos los repositorios hermanos basados en este paquete DEBEN consultar el **cuadrante extendido común (~500 km de margen)**:

- **Bounding Box WGS84 común:** `minlongitude = -75.0`, `minlatitude = -28.0`, `maxlongitude = -52.0`, `maxlatitude = -5.0` (`[-75.0, -28.0, -52.0, -5.0]`).
- **Cobertura geográfica:** `100%` de Bolivia + sur y oriente de Perú (Puno, Tacna, Moquegua, Cusco, Madre de Dios) + norte grande de Chile (Arica y Parinacota, Tarapacá, Antofagasta, Atacama) + noroeste argentino (Jujuy, Salta, Catamarca, Tucumán) + Paraguay + occidente de Brasil (Acre, Rondônia, Mato Grosso, Mato Grosso do Sul / Pantanal).

## 2. Catálogo de Repositorios Hermanos Previstos por Nivel de Apertura

### Nivel A — APIs FDSNWS 1.2 abiertas listas para sincronización automatizada inmediata

| Repo hermano sugerido | Agencia / Origen | Endpoint oficial FDSN / Bulk | Licencia / Términos | Aporte principal a la triangulación |
| :--- | :--- | :--- | :--- | :--- |
| `sismos-usgs` | **USGS ComCat** (EE.UU.) | `https://earthquake.usgs.gov/fdsnws/event/1/query`[^usgs-fdsn] | Dominio Público (`17 U.S.C. §105`), sin API key | Cobertura continua `1900–presente`, alias `ids`, `gap`, `rms`, `nst`, `mmi`, *moment tensors*. |
| `sismos-emsc` | **EMSC / CSEM** (Europa) | `https://www.seismicportal.eu/fdsnws/event/1/query` + `/eventid/`[^emsc-fdsn] | **CC BY 4.0** | Detección rápida en vivo, *push* WebSocket y servicio oficial de cruce de `EventID` entre agencias. |
| `sismos-gfz` | **GFZ GEOFON** (Alemania / Europa) | `https://geofon.gfz.de/fdsnws/event/1/query`[^gfz-geofon] | **CC BY 4.0** | Alta densidad en Andes Centrales gracias a la red **IPOC (`CX`)** en el norte de Chile + `Mw` y magnitud de energía `Me`. |
| `sismos-usp-br` | **Centro de Sismologia da USP / RSBR** (Brasil) | `http://www.moho.iag.usp.br/fdsnws/event/1/query`[^usp-fdsn] | Servicio FDSN abierto con atribución académica | Sismicidad intraplaca del flanco oriental (Pantanal, Chaco, Rondônia, Acre ↔ Santa Cruz, Beni, Pando) + estaciones `BL`/`BR`/`ON`. |
| `sismos-isc` | **ISC Bulletin** (Reino Unido / Global) | `https://www.isc.ac.uk/fdsnws/event/1/query`[^isc-fdsn] | Uso científico abierto con atribución ISC | Catálogo relocalizado de referencia mundial que integra fases de `>130` agencias (incluyendo soluciones contribuyentes de Chile, Perú, Argentina, Brasil y Bolivia). |
| `sismos-gcmt` | **Global CMT** (EE.UU. / Lamont-Doherty) | `https://www.globalcmt.org/CMTfiles.html` (`.ndk`)[^gcmt-catalog] | Abierto con citación bibliográfica | Mecanismos focales (`strike`, `dip`, `rake`, tensor de momento `Mw`) para `M >= 4.8` en la losa de Nazca. |

### Nivel B — Portales de Datos Abiertos, repositorios DOI y formas de onda FDSN

| Repo hermano sugerido | Agencia / Origen | Fuente oficial | Licencia / Condición | Aporte principal |
| :--- | :--- | :--- | :--- | :--- |
| `sismos-igp-pe` | **IGP / CENSIS** (Perú) | `https://catalogo.datosabiertos.gob.pe/` (Catálogo Sísmico desde `1960`)[^igp-datos-abiertos] | Datos Abiertos Perú (revisar metadato de recurso) | Sismicidad local `M < 4.0` en Puno, Tacna, Moquegua y Madre de Dios (frontera oeste/norte de Bolivia). |
| `sismos-csn-cl` | **CSN — U. de Chile** (Chile) | Archivo relocalizado en Zenodo (`1982–2020`)[^csn-zenodo] + redes `C`/`C1`/`CX` vía FDSN/ISC | Abierto (Zenodo) / revisar ToS antes de automatizar `sismologia.cl` | Sismicidad local de alta densidad en Arica, Tarapacá y Antofagasta (colindante con Potosí y Oruro). |
| `sismos-inpres-ar` | **INPRES** (Argentina) | Soluciones contribuyentes en **ISC** o portal `inpres.gob.ar` (previa revisión de ToS) | Vía ISC (abierto con cita) / verificar ToS web | Sismicidad local en Jujuy y Salta (colindante con Sud Lípez, Tarija y Chuquisaca). |
| `sismos-fdsn-estaciones` | **EarthScope + EIDA + RSBR** | `service.earthscope.org/fdsnws/{station,dataselect}/1/` y `rsbr.iag.usp.br/fdsnws/{station,dataselect}/1/`[^usp-fdsn] | FDSN abierto (redes abiertas: `GT.LPAZ`, `II.SIV`, `CX.*`, `BL.*`) | Metadatos `StationXML` y formas de onda calibradas `MiniSEED` *(nota: EarthScope retiró `/fdsnws/event/1/query` con `HTTP 410 Gone`)*. |

## 3. Contrato Canónico Interoperable de Eventos (`fdsn_events`)

Para que cualquier repositorio hermano pueda federarse sin fricción con `andres-chirinos/sismos` en DuckDB (ver [Triangulación Multiagencia en el Cuadrante de Bolivia](../computations/triangulacion_multiagencia_bolivia.md)), su distribución principal (`data/fdsn_events.{csv,parquet}`) DEBE exponer el subconjunto normalizado FDSN 1.2:

- `agencia_codigo` (`string`, obligatorio: `usgs`, `emsc`, `gfz`, `isc`, `gcmt`, `usp_br`, `igp_pe`, `csn_cl`, `inpres_ar`).
- `evento_id_agencia` (`string`, obligatorio, clave única dentro de la agencia).
- `fecha_hora_utc` (`datetime`, obligatorio, formato `%Y-%m-%d %H:%M:%S`, único campo `datetime` del Table Schema para compatibilidad con `odkn profile`).
- `latitud` y `longitud` (`number`, WGS84 en grados decimales).
- `profundidad_km` (`number`, opcional, kilómetros positivos hacia abajo).
- `magnitud` (`number`) y `tipo_magnitud` (`string`, ej. `Mw`, `mww`, `mb`, `ML`, `Me`).
- `region_texto` (`string`, opcional), `estado_revision` (`string`, ej. `reviewed`/`automatic`), `n_estaciones` (`integer`, opcional), `gap_azimutal` (`number`, opcional), `rms_s` (`number`, opcional), `url_evento` (`string`, URI), `licencia_origen` (`string`, SPDX o URL de política).

## 4. Criterio Normativo de Triangulación Espacio-Temporal

Dos soluciones provenientes de distintas agencias se asocian al mismo evento físico cuando cumplen simultáneamente las tolerancias base (parametrizables en SQL):

1. **Ventana temporal UTC:** `ABS(epoch(t_a) - epoch(t_b)) <= 30` segundos (ampliable a `60 s` para eventos históricos anteriores a `2015` o telesismos profundos).
2. **Distancia epicentral Haversine:** `distancia_km <= 75.0` km (refinable a `<= 50.0` km en soluciones revisadas modernas con `>= 10` estaciones).
3. **Diferencia de profundidad (cuando ambas están presentes):** `ABS(prof_a - prof_b) <= 50.0` km (ampliable a `100.0` km en eventos con profundidad fija por defecto `10 km` o `33 km`).
4. **Diferencia de magnitud:** `ABS(mag_a - mag_b) <= 1.0` unidad de magnitud (considerando sesgos sistemáticos conocidos entre `ML`, `mb` y `Mw`).
5. **Trazabilidad obligatoria:** Las agregaciones de consenso DEBEN preservar siempre el identificador original de cada agencia (`agencia_codigo`, `evento_id_agencia`) y reportar la dispersión epistémica (`n_agencias`, desviación estándar de latitud/longitud/profundidad/magnitud y distancia máxima entre epicentros reportados).

[^usgs-fdsn]: USGS Earthquake Hazards Program, FDSN Event Web Service, https://earthquake.usgs.gov/fdsnws/event/1/.
[^emsc-fdsn]: EMSC / CSEM SeismicPortal, FDSN Event Web Service (CC BY 4.0), https://www.seismicportal.eu/fdsn-wsevent.html.
[^gfz-geofon]: GFZ German Research Centre for Geosciences, GEOFON FDSN Event Web Service (CC BY 4.0), https://geofon.gfz.de/fdsnws/event/1/.
[^isc-fdsn]: International Seismological Centre (ISC), FDSN Data Center profile, https://www.fdsn.org/datacenters/detail/ISC/.
[^usp-fdsn]: Centro de Sismologia da Universidade de São Paulo (USP) / RSBR, FDSN Data Center profile, https://www.fdsn.org/datacenters/detail/USP/.
[^gcmt-catalog]: Global Centroid Moment Tensor Project, ASCII NDK catalog archives, https://www.globalcmt.org/CMTfiles.html.
[^igp-datos-abiertos]: Plataforma Nacional de Datos Abiertos del Perú (IGP Catálogo Sísmico), https://catalogo.datosabiertos.gob.pe/.
[^csn-zenodo]: Centro Sismológico Nacional (Universidad de Chile), Chilean Seismic Catalogue 1982–mid-2020 (Zenodo), https://zenodo.org/records/13146436.
[^src-migracion]: Detalle de la suspensión de extracción automatizada del OSC en `/rules/migracion_portal_wordpress_2026.md`.
