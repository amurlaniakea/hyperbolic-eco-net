# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/); versionado semántico.

## [0.2.0] - 2026-12-17

### Añadido
- Licencia AGPL-3.0-or-later (`LICENSE`), cabeceras SPDX, `pyproject.toml`, `CITATION.cff` y CI con `unittest`.
- Guía didáctica trilingüe (ES/EN/FR) con ocho secciones plegables en la página, incluida una sobre espacio latente, borde del disco y telaraña.
- Experimento 4 (barrido de percolación en μ) y experimento 5 (rampa de luz, susceptibilidad de clústeres finitos y tamaño finito).
- Tests de paridad con la web, de geodésicas y de percolación.
- README completo con modelo, instalación, resultados, límites y referencias.

### Cambiado
- El núcleo Python replica el modelo de la web: mediodía a las 12 h, μ(t), refuerzo del nodo solar, capas por radio y parámetros por defecto (N = 75, R_max = 4,4, α = 0,85).
- Experimentos 1 y 2 promedian 30 redes y muestran bandas de ±1 desviación típica.
- La página ordena sus secciones (indicadores, laboratorio, guía, epistemología, arquitectura plegada) y elimina bloques duplicados.

### Corregido
- `angular_distance` con ángulos sin normalizar.
- `build_ecosystem_layout` con `r_max` pequeño: ahora lanza un `ValueError` claro.
- La capa de cada nodo coincide con su radio.

## [0.1.0] - 2026-12-17

- Versión inicial: vista previa web, núcleo Python y experimentos 1-3.
