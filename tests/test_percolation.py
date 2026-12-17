# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Tests for the percolation helpers and the day/night connectivity trend."""

from __future__ import annotations

import unittest

import networkx as nx
import numpy as np

from eco_hyperbolic.network_dynamics import (
    build_ecosystem_layout,
    finite_cluster_susceptibility,
    giant_component_fraction,
    sample_diel_graph,
)


class TestSusceptibility(unittest.TestCase):
    def test_single_component_is_zero(self) -> None:
        self.assertEqual(finite_cluster_susceptibility(nx.path_graph(6)), 0.0)

    def test_known_clusters(self) -> None:
        g = nx.disjoint_union_all([nx.path_graph(5), nx.path_graph(2), nx.path_graph(1)])
        # finite clusters of sizes 2 and 1: (4 + 1) / (2 + 1)
        self.assertAlmostEqual(finite_cluster_susceptibility(g), 5.0 / 3.0)
        self.assertAlmostEqual(giant_component_fraction(g), 5.0 / 8.0)


class TestDayNightTrend(unittest.TestCase):
    def test_noon_is_at_least_as_connected_as_night(self) -> None:
        night, noon = [], []
        for seed in range(20):
            layout = build_ecosystem_layout(75, seed=seed)
            rng = np.random.default_rng(seed)
            night.append(giant_component_fraction(sample_diel_graph(layout, 0.0, rng=rng)))
            noon.append(giant_component_fraction(sample_diel_graph(layout, 12.0, rng=rng)))
        self.assertGreaterEqual(np.mean(noon), np.mean(night))
        self.assertGreater(np.mean(noon), 0.99)


if __name__ == "__main__":
    unittest.main()
