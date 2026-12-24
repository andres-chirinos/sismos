# Datasets

* [Sismología de Bolivia — Catálogo Activo (Portal WordPress OSC)](sismologia_bolivia.md) - Serie activa de eventos sísmicos validados extraídos de `https://osc.org.bo/detalle-sismo/` (`ID=1..5605+`, 2009–2026), con `intensidad_mm`, marca temporal UTC y textos con tildes reparadas.
* [Sismología de Bolivia — Catálogo Histórico Congelado (Portal Joomla 2009–2026)](sismologia_bolivia_historica.md) - Línea base inmutable del portal Joomla retirado (`4,777` filas, `ID=1..5602`) que preserva `responsable`, `referencias`, precisión histórica y los dos registros eliminados en vivo (`5537`, `5539`).
* [Detecciones Sísmicas Preliminares (`auto_bul`)](sismologia_preliminar.md) - Registro acumulativo (*append-only*) de detecciones automáticas preliminares publicadas en `/detalle-auto/?ID=<N>` con etiqueta `PRELIMINAR`.
* [Estaciones Sísmicas del Observatorio San Calixto](estaciones_sismicas.md) - Catálogo de las `17` estaciones sísmicas permanentes del OSC con sus prefijos FDSN (`CHA_NET_LOC`), sensores, canales, transmisión y coordenadas.
* [Registros Diarios de Helicorders (Metadatos)](registros_helicorders.md) - Bitácora diaria acumulativa (*append-only*) de metadatos HTTP de sismogramas GIF (`url_gif`, estado, tamaño, `Last-Modified`) sin almacenar binarios en Git.
* [Publicaciones y Documentación del Observatorio San Calixto](publicaciones_osc.md) - Catálogo unificado de `214` documentos sísmicos oficiales (informes, boletines mensuales, anuales, especiales y normativa/prevención) sin almacenar archivos PDF en Git.
* [Glosario Sísmico Institucional del OSC](glosario_sismico.md) - Tabla estructurada de los `72` términos sísmicos publicados en las 17 pestañas alfabéticas de `/cultura/`, sincronizada con `concepts/`.
