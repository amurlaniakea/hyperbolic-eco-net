# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Tests for the network model, geodesics and parity with the web lab (docs/index.html).

GOLDEN_* values were computed by running the JavaScript functions computeDielState,
connectionProb and localEventRate extracted from docs/index.html (defaults of the web lab).
"""

from __future__ import annotations

import unittest

import numpy as np

from eco_hyperbolic.diel_thermodynamics import (
    connection_probability,
    effective_temperature,
    event_rate_per_area,
    interaction_reach,
    solar_luminosity,
)
from eco_hyperbolic.geometry import angular_distance, hyperbolic_distance
from eco_hyperbolic.network_dynamics import (
    TIER_PERIPHERAL,
    TIER_REGIONAL,
    TIER_SOLAR,
    build_ecosystem_layout,
    giant_component_fraction,
    sample_diel_graph,
)
from eco_hyperbolic.viz import hyperbolic_geodesic_points
from eco_hyperbolic.geometry import to_poincare_disk

GOLDEN_DIEL = {  # hour: (L, T_eff, mu)
    0: (0.0, 0.25, 2.15),
    9: (0.7071067811865475, 1.0278174593052023, 3.104594154601839),
    12: (1.0, 1.35, 3.5),
}
GOLDEN_PROB = [  # (x, hub_pair, hour, p)
    (2.0, False, 12, 0.7523361988609284),
    (3.0, False, 12, 0.5915484699393357),
    (3.0, True, 12, 0.7009554663192126),
    (3.0, True, 7.5, 0.4685070149894347),
    (4.0, False, 7.5, 0.12054360777078908),
]
GOLDEN_RATE = [(0.5, 12, 0.08030349703232739), (0.5, 0, 0.008030349703232739),
               (2.0, 12, 0.1772190468071681), (2.0, 0, 0.22990579045254242), (4.0, 12, 0.9700877390344784)]


class TestGeometryFixes(unittest.TestCase):
    def test_angular_distance_wraps(self) -> None:
        self.assertAlmostEqual(float(angular_distance(0.1, 2 * np.pi + 0.2)), 0.1, places=9)
        self.assertAlmostEqual(float(angular_distance(0.0, np.pi)), np.pi, places=9)
        self.assertAlmostEqual(float(angular_distance(-0.3, 0.3)), 0.6, places=9)

    def test_distance_antipodal_and_symmetry(self) -> None:
        self.assertAlmostEqual(float(hyperbolic_distance(np.array(2.0), np.array(0.0), np.array(2.0), np.array(np.pi))), 4.0, places=9)
        a = float(hyperbolic_distance(np.array(1.0), np.array(0.3), np.array(2.5), np.array(2.0)))
        b = float(hyperbolic_distance(np.array(2.5), np.array(2.0), np.array(1.0), np.array(0.3)))
        self.assertAlmostEqual(a, b, places=12)


class TestWebParity(unittest.TestCase):
    def test_diel_state(self) -> None:
        for hour, (lum, temp, mu) in GOLDEN_DIEL.items():
            self.assertAlmostEqual(solar_luminosity(hour), lum, places=9)
            self.assertAlmostEqual(float(effective_temperature(hour)), temp, places=9)
            self.assertAlmostEqual(float(interaction_reach(hour)), mu, places=9)
        for hour in (0, 6, 18, 21):
            self.assertAlmostEqual(solar_luminosity(hour), 0.0, places=9)

    def test_connection_probability(self) -> None:
        for x, hub, hour, expected in GOLDEN_PROB:
            lum = solar_luminosity(hour)
            mu = float(interaction_reach(hour)) + (0.65 * lum if hub else 0.0)
            p = connection_probability(np.array([x]), t_eff=float(effective_temperature(hour)), mu=mu)
            self.assertAlmostEqual(float(p[0]), expected, places=9)

    def test_event_rate(self) -> None:
        for r, hour, expected in GOLDEN_RATE:
            self.assertAlmostEqual(float(event_rate_per_area(r, hour)), expected, places=9)


class TestLayoutAndGraph(unittest.TestCase):
    def test_tiers_match_radii(self) -> None:
        lay = build_ecosystem_layout(120, 4.4, 0.85, seed=3)
        r, tiers = lay["r"], lay["tiers"]
        self.assertEqual(r[0], 0.0)
        self.assertEqual(tiers[0], TIER_SOLAR)
        self.assertTrue(np.all((r[tiers == TIER_REGIONAL] >= 1.2) & (r[tiers == TIER_REGIONAL] <= 2.55)))
        self.assertTrue(np.all((r[tiers == TIER_PERIPHERAL] >= 2.6) & (r[tiers == TIER_PERIPHERAL] <= 4.4)))
        self.assertTrue(np.all((lay["theta"] >= 0.0) & (lay["theta"] < 2 * np.pi)))
        self.assertTrue(np.allclose(lay["dist_matrix"], lay["dist_matrix"].T))

    def test_small_rmax_is_rejected_clearly(self) -> None:
        with self.assertRaises(ValueError):
            build_ecosystem_layout(20, r_max=1.0)

    def test_graph_is_reproducible_and_day_is_denser(self) -> None:
        lay = build_ecosystem_layout(75, 4.4, 0.85, seed=42)
        g1 = sample_diel_graph(lay, 12.0, rng=np.random.default_rng(5))
        g2 = sample_diel_graph(lay, 12.0, rng=np.random.default_rng(5))
        self.assertEqual(sorted(g1.edges()), sorted(g2.edges()))
        noon = np.mean([sample_diel_graph(lay, 12.0, rng=np.random.default_rng(s)).number_of_edges() for s in range(30)])
        night = np.mean([sample_diel_graph(lay, 0.0, rng=np.random.default_rng(s)).number_of_edges() for s in range(30)])
        self.assertGreater(noon, night)

    def test_giant_component_fraction(self) -> None:
        lay = build_ecosystem_layout(40, 4.4, 0.85, seed=1)
        g = sample_diel_graph(lay, 12.0, rng=np.random.default_rng(0))
        self.assertTrue(0.0 < giant_component_fraction(g) <= 1.0)


class TestGeodesic(unittest.TestCase):
    def test_arc_is_orthogonal_to_boundary_and_inside_disk(self) -> None:
        p1 = tuple(float(v[0]) for v in to_poincare_disk(np.array([2.0]), np.array([0.4])))
        p2 = tuple(float(v[0]) for v in to_poincare_disk(np.array([3.0]), np.array([2.0])))
        gx, gy = hyperbolic_geodesic_points(p1, p2, n_pts=200)
        self.assertTrue(np.all(np.hypot(gx, gy) < 1.0))
        self.assertAlmostEqual(float(gx[0]), p1[0], places=9)
        self.assertAlmostEqual(float(gx[-1]), p2[0], places=9)
        # fit the circle through three points of the arc
        a = np.column_stack([2 * gx[[0, 100, -1]], 2 * gy[[0, 100, -1]], -np.ones(3)])
        b = gx[[0, 100, -1]] ** 2 + gy[[0, 100, -1]] ** 2
        cx, cy, k = np.linalg.solve(a, b)
        # x^2 + y^2 = 2 cx x + 2 cy y - k with k = |c|^2 - R^2; orthogonality to the unit circle <=> k = 1
        self.assertAlmostEqual(float(k), 1.0, places=6)

    def test_diameter_is_straight(self) -> None:
        gx, gy = hyperbolic_geodesic_points((0.0, 0.0), (0.5, 0.0), n_pts=5)
        self.assertTrue(np.allclose(gy, 0.0))


if __name__ == "__main__":
    unittest.main()
