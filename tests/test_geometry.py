# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Unit tests for hyperbolic geometry and diel thermodynamics."""

from __future__ import annotations

import unittest
import numpy as np

from eco_hyperbolic.diel_thermodynamics import connection_probability, effective_temperature, solar_luminosity
from eco_hyperbolic.geometry import hyperbolic_area, hyperbolic_distance, sample_exponential_radii, to_poincare_disk


class TestGeometryAndDiel(unittest.TestCase):
    def test_hyperbolic_area_monotonic(self) -> None:
        a1 = hyperbolic_area(1.0)
        a2 = hyperbolic_area(2.0)
        self.assertGreater(a2, a1)
        self.assertGreater(a1, 0.0)

    def test_poincare_disk_inside_unit_circle(self) -> None:
        r = np.linspace(0.0, 4.0, 25)
        theta = np.linspace(0.0, 2.0 * np.pi, 25)
        x, y = to_poincare_disk(r, theta)
        rho = np.hypot(x, y)
        self.assertTrue(np.all(rho < 1.0))

    def test_diel_cycle_bounds(self) -> None:
        t = np.linspace(0.0, 24.0, 49)
        lum = solar_luminosity(t)
        self.assertTrue(np.all(lum >= 0.0))
        self.assertTrue(np.all(lum <= 1.0))
        temps = effective_temperature(t, t_min=0.2, delta_t=0.8)
        self.assertAlmostEqual(float(np.min(temps)), 0.2, places=6)
        self.assertAlmostEqual(float(np.max(temps)), 1.0, places=6)

    def test_radii_and_connection_prob(self) -> None:
        rng = np.random.default_rng(0)
        radii = sample_exponential_radii(30, r_max=3.5, alpha=1.0, rng=rng)
        self.assertEqual(len(radii), 30)
        self.assertTrue(np.all((radii >= 0.0) & (radii <= 3.5)))
        d = hyperbolic_distance(radii[:, None], np.zeros((30, 1)), radii[None, :], np.zeros((1, 30)))
        p = connection_probability(d, t_eff=0.5, mu=2.5)
        self.assertTrue(np.all((p >= 0.0) & (p <= 1.0)))


if __name__ == "__main__":
    unittest.main()
