# Hyperbolic Eco-Net Lab

Laboratorio de una **red ecológica en el plano hiperbólico** (disco de Poincaré) con **ciclo día/noche**: la luz controla qué enlaces entre nodos aparecen. Incluye una página interactiva sin dependencias y un paquete Python reproducible.

**Demo:** https://amurlaniakea.github.io/hyperbolic-eco-net/ (ES / EN / FR, con guía didáctica plegable)

> English summary: a toy model of an ecosystem network embedded in the hyperbolic plane (Poincaré disk) whose link probabilities follow a day/night cycle. Zero-dependency web demo + Python package + tests. Not field data: a mathematical sandbox for hypotheses.

## Idea

- **Radio r** = escala jerárquica (centro: nodo solar; después regionales; en el borde, micro-nodos periféricos). El área hiperbólica crece como `2π(cosh r − 1)`, así que la periferia aloja muchos más nodos.
- **Ángulo θ** = proximidad ecológica latente.
- **Distancia** `x_ij = arccosh(cosh r_i cosh r_j − sinh r_i sinh r_j cos Δθ)`.
- **Día/noche**: `L(t) = max(0, sin(2π(t − 6)/24))` (amanecer 6:00, mediodía 12:00, noche 18:00–6:00).

```
p_ij(t) = 1 / (1 + exp((x_ij − μ(t)) / T_eff(t)))
T_eff(t) = T_min + ΔT · L(t)          # por defecto 0,25 + 1,10·L
μ(t)     = μ_noche + A · L(t)         # por defecto 2,15 + 1,35·L; +0,65·L en enlaces con el nodo solar
```

Parámetros por defecto: N = 75, R_max = 4,4, α = 0,85. Capas: solar r = 0; regionales 1,2 ≤ r ≤ 2,55 (densidad ~ sinh(0,7αr), 18 % de los nodos); periféricos r ≥ 2,6 (densidad ~ sinh(αr)).

## Instalación y uso

```bash
git clone https://github.com/amurlaniakea/hyperbolic-eco-net.git
cd hyperbolic-eco-net
python3 -m pip install -e .          # numpy, networkx, matplotlib
python3 -m unittest discover -s tests -v
python3 experiments/02_diel_connectivity_cycle.py   # escribe outputs/*.png
```

Sin instalar: `PYTHONPATH=src python3 experiments/...`. La web es `docs/index.html` (ábrelo en el navegador).

## Experimentos

| Script | Qué muestra |
|---|---|
| `01_radial_event_scaling.py` | Crecimiento exponencial del área y de la tasa de eventos supuesta (analítico). |
| `02_diel_connectivity_cycle.py` | Densidad y componente gigante S₁/N durante 48 h, media de 30 redes ± 1 desviación típica. |
| `03_interactive_poincare_ecosystem.py` | Disco con geodésicas y control deslizante de hora. |
| `04_percolation_sweep.py` | S₁/N frente a un umbral μ constante, a T de noche y de mediodía. |

Resultados con los parámetros por defecto (30 redes de 75 nodos, una muestra por red y hora):

| | medianoche | mediodía |
|---|---|---|
| densidad de enlaces | 0,054 | 0,245 |
| S₁/N medio | 0,926 | 1,000 |

En el barrido (exp. 4) el componente gigante supera el 50 % desde μ ≈ 1,62 a T = 0,25, y ya en μ = 0 (límite inferior de la rejilla) a T = 1,35: con temperatura alta la conectividad la dominan los enlaces largos casi aleatorios, no el umbral μ. Las cifras salen de ejecutar los scripts; las figuras están en `outputs/`.

## Paridad con la web

`docs/index.html` y `src/eco_hyperbolic/` usan las mismas fórmulas (L, T_eff, μ(t), refuerzo del hub, p_ij, tasa de eventos, capas). `tests/test_model.py` fija valores de referencia calculados ejecutando las funciones JavaScript de la web. La web sortea con `Math.random` y Python con semillas, así que los grafos concretos difieren aunque las estadísticas sean comparables.

## Límites del modelo

- No usa datos de campo; es una maqueta para formular hipótesis.
- «Temperatura» y «alcance» son parámetros efectivos: no hay conservación de energía ni flujo energético simulado.
- La tasa de eventos por tramos (núcleo ligado a la luz, periferia con base nocturna) es una suposición, y solo alimenta los destellos y el exp. 1, no la construcción del grafo.
- La probabilidad usa `(x − μ)/T`, sin el factor ½ de Krioukov et al. (2010); T no es directamente comparable con la de ese artículo.
- Con N pequeño los resultados varían entre redes; hay que promediar (los experimentos 2 y 4 lo hacen).

## Referencias

- Krioukov, Papadopoulos, Kitsak, Vahdat, Boguñá (2010). *Hyperbolic geometry of complex networks*. Phys. Rev. E 82, 036106.
- Blonder, Wey, Dornhaus, James, Sih (2012). *Temporal dynamics and network analysis*. Methods Ecol. Evol. 3, 958–972.

(La referencia de Blonder et al. está comprobada; verifica las demás antes de una publicación.)

## Cómo citar

Ver `CITATION.cff`. DOI de Zenodo: pendiente.

## Licencia

AGPL-3.0-or-later (ver `LICENSE`). © 2026 Pedro Sordo Martínez · [dev.to/magopredator](https://dev.to/magopredator) · «Tecnosfera al servicio de la biosfera».
