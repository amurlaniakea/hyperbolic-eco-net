# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Ecosystem network construction and diel graph sampling (mirrors the web lab in docs/index.html)."""

from __future__ import annotations

import networkx as nx
import numpy as np

from .diel_thermodynamics import (
    connection_probability,
    effective_temperature,
    interaction_reach,
    solar_luminosity,
)
from .geometry import hyperbolic_distance, sample_exponential_radii

TIER_SOLAR, TIER_REGIONAL, TIER_PERIPHERAL = 0, 1, 2


def build_ecosystem_layout(
    n_total: int = 75,
    r_max: float = 4.4,
    alpha: float = 0.85,
    seed: int = 42,
    regional_fraction: float = 0.18,
) -> dict[str, np.ndarray]:
    """Generate radii r, angles theta, tiers (0=solar hub at r=0, 1=regional, 2=peripheral) and distances.

    Regional nodes: r in [1.2, min(2.55, r_max - 0.4)] with density ~ sinh(0.7 alpha r).
    Peripheral nodes: r in [min(2.6, r_max - 0.3), r_max] with density ~ sinh(alpha r).
    """
    if r_max <= 1.6:
        raise ValueError("r_max must be > 1.6 so that the regional tier [1.2, r_max - 0.4] is non-empty")
    rng = np.random.default_rng(seed)
    n_total = max(3, int(n_total))
    n_reg = min(max(4, int(round(regional_fraction * n_total))), n_total - 1)

    r = np.zeros(n_total, dtype=float)
    theta = np.zeros(n_total, dtype=float)
    tiers = np.full(n_total, TIER_PERIPHERAL, dtype=int)
    tiers[0] = TIER_SOLAR

    r[1 : 1 + n_reg] = sample_exponential_radii(
        n_reg, r_max=min(2.55, r_max - 0.4), alpha=alpha * 0.7, rng=rng, r_min=1.2
    )
    base = 2.0 * np.pi * np.arange(n_reg) / n_reg
    theta[1 : 1 + n_reg] = (base + rng.uniform(-0.175, 0.175, size=n_reg)) % (2.0 * np.pi)
    tiers[1 : 1 + n_reg] = TIER_REGIONAL

    n_periph = n_total - (1 + n_reg)
    if n_periph > 0:
        r[1 + n_reg :] = sample_exponential_radii(
            n_periph, r_max=r_max, alpha=alpha, rng=rng, r_min=min(2.6, r_max - 0.3)
        )
        theta[1 + n_reg :] = rng.uniform(0.0, 2.0 * np.pi, size=n_periph)

    dist_matrix = hyperbolic_distance(r[:, None], theta[:, None], r[None, :], theta[None, :])
    np.fill_diagonal(dist_matrix, 0.0)
    return {"r": r, "theta": theta, "tiers": tiers, "dist_matrix": dist_matrix}


def connection_probabilities(
    layout: dict[str, np.ndarray],
    t: float,
    mu: float | None = None,
    mu_night: float = 2.15,
    mu_amplitude: float = 1.35,
    hub_boost: float = 0.65,
    t_min: float = 0.25,
    delta_t: float = 1.10,
    day_period: float = 24.0,
    sunrise_hour: float = 6.0,
) -> np.ndarray:
    """Pairwise p_ij(t). If mu is given it is a constant threshold (no day modulation, no hub boost)."""
    t_eff = float(effective_temperature(t, t_min=t_min, delta_t=delta_t, day_period=day_period, sunrise_hour=sunrise_hour))
    if mu is not None:
        return connection_probability(layout["dist_matrix"], t_eff=t_eff, mu=mu)
    lum = solar_luminosity(t, day_period=day_period, sunrise_hour=sunrise_hour)
    mu_t = float(interaction_reach(t, mu_night=mu_night, mu_amplitude=mu_amplitude, day_period=day_period, sunrise_hour=sunrise_hour))
    hub = layout["tiers"] == TIER_SOLAR
    pair_with_hub = hub[:, None] | hub[None, :]
    mu_matrix = mu_t + hub_boost * lum * pair_with_hub
    return connection_probability(layout["dist_matrix"], t_eff=t_eff, mu=mu_matrix)


def sample_diel_graph(
    layout: dict[str, np.ndarray],
    t: float,
    rng: np.random.Generator | None = None,
    **kwargs: float | None,
) -> nx.Graph:
    """Sample an undirected graph at time t. kwargs are those of connection_probabilities."""
    gen = rng if rng is not None else np.random.default_rng()
    r, theta, tiers = layout["r"], layout["theta"], layout["tiers"]
    probs = connection_probabilities(layout, t, **kwargs)
    n_nodes = len(r)

    upper_i, upper_j = np.triu_indices(n_nodes, k=1)
    active = gen.random(size=len(upper_i)) < probs[upper_i, upper_j]

    graph = nx.Graph()
    for idx in range(n_nodes):
        graph.add_node(idx, r=float(r[idx]), theta=float(theta[idx]), tier=int(tiers[idx]))
    for u_idx, v_idx in zip(upper_i[active], upper_j[active]):
        graph.add_edge(int(u_idx), int(v_idx), probability=float(probs[u_idx, v_idx]))
    return graph


def giant_component_fraction(graph: nx.Graph) -> float:
    """S1/N: size of the largest connected component over the number of nodes."""
    n_nodes = graph.number_of_nodes()
    if n_nodes == 0:
        return 0.0
    return len(max(nx.connected_components(graph), key=len)) / n_nodes


def finite_cluster_susceptibility(graph: nx.Graph) -> float:
    """Percolation susceptibility of the finite clusters: sum(s^2) / sum(s) over all components but the largest.

    Returns 0.0 when the graph has a single component. In finite networks it peaks near the
    connectivity transition but does not diverge.
    """
    sizes = sorted((len(c) for c in nx.connected_components(graph)), reverse=True)
    if len(sizes) <= 1:
        return 0.0
    finite = np.asarray(sizes[1:], dtype=float)
    return float(np.sum(finite**2) / np.sum(finite))
