# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Ecosystem network construction and diel graph sampling."""

from __future__ import annotations

import networkx as nx
import numpy as np

from .diel_thermodynamics import connection_probability, effective_temperature
from .geometry import hyperbolic_distance, sample_exponential_radii


def build_ecosystem_layout(
    n_total: int = 80,
    r_max: float = 4.0,
    alpha: float = 1.0,
    seed: int = 42,
) -> dict[str, np.ndarray]:
    """Generate node radii r, angles theta, and tier labels (0=solar, 1=regional, 2=peripheral)."""
    rng = np.random.default_rng(seed)
    n_total = max(3, n_total)

    r = np.zeros(n_total, dtype=float)
    theta = np.zeros(n_total, dtype=float)
    tiers = np.full(n_total, 2, dtype=int)

    r[0] = 0.05
    theta[0] = 0.0
    tiers[0] = 0

    n_reg = max(2, int(0.15 * (n_total - 1)))
    r[1 : 1 + n_reg] = rng.uniform(0.6, min(1.8, 0.5 * r_max), size=n_reg)
    theta[1 : 1 + n_reg] = np.linspace(0.0, 2.0 * np.pi, n_reg, endpoint=False)
    tiers[1 : 1 + n_reg] = 1

    n_periph = n_total - (1 + n_reg)
    if n_periph > 0:
        r[1 + n_reg :] = sample_exponential_radii(n_periph, r_max=r_max, alpha=alpha, rng=rng)
        theta[1 + n_reg :] = rng.uniform(0.0, 2.0 * np.pi, size=n_periph)

    dist_matrix = hyperbolic_distance(r[:, None], theta[:, None], r[None, :], theta[None, :])
    np.fill_diagonal(dist_matrix, 0.0)

    return {
        "r": r,
        "theta": theta,
        "tiers": tiers,
        "dist_matrix": dist_matrix,
    }


def sample_diel_graph(
    layout: dict[str, np.ndarray],
    t: float,
    mu: float = 3.2,
    t_min: float = 0.25,
    delta_t: float = 0.75,
    day_period: float = 24.0,
    rng: np.random.Generator | None = None,
) -> nx.Graph:
    """Sample an undirected graph at time t using T_eff(t) and hyperbolic distances."""
    gen = rng if rng is not None else np.random.default_rng()
    r = layout["r"]
    theta = layout["theta"]
    tiers = layout["tiers"]
    dist_matrix = layout["dist_matrix"]
    n_nodes = len(r)

    t_eff = float(effective_temperature(t, t_min=t_min, delta_t=delta_t, day_period=day_period))
    probs = connection_probability(dist_matrix, t_eff=t_eff, mu=mu)

    upper_i, upper_j = np.triu_indices(n_nodes, k=1)
    draws = gen.random(size=len(upper_i))
    active = draws < probs[upper_i, upper_j]

    graph = nx.Graph()
    for idx in range(n_nodes):
        graph.add_node(idx, r=float(r[idx]), theta=float(theta[idx]), tier=int(tiers[idx]))

    for u_idx, v_idx in zip(upper_i[active], upper_j[active]):
        graph.add_edge(int(u_idx), int(v_idx), weight=float(probs[u_idx, v_idx]))

    return graph
