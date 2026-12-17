# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Diel luminosity cycle, effective temperature, and connection probabilities."""

from __future__ import annotations

import numpy as np


def solar_luminosity(t: np.ndarray | float, day_period: float = 24.0) -> np.ndarray | float:
    """Normalized solar luminosity L(t) in [0, 1] over a diel period."""
    phase = 2.0 * np.pi * (np.asarray(t) / day_period)
    val = np.maximum(0.0, np.sin(phase))
    return float(val) if np.ndim(t) == 0 else val


def effective_temperature(
    t: np.ndarray | float,
    t_min: float = 0.25,
    delta_t: float = 0.75,
    day_period: float = 24.0,
) -> np.ndarray | float:
    """Effective temperature T_eff(t) = T_min + delta_T * L(t)."""
    lum = solar_luminosity(t, day_period=day_period)
    return t_min + delta_t * lum


def event_rate_per_area(
    r: np.ndarray | float,
    t: np.ndarray | float,
    lambda_0: float = 0.1,
    alpha: float = 1.0,
    light_coupling: float = 0.6,
    day_period: float = 24.0,
) -> np.ndarray | float:
    """Local event rate per hyperbolic unit area at radius r and time t."""
    lum = solar_luminosity(t, day_period=day_period)
    light_factor = 1.0 + light_coupling * lum
    return lambda_0 * np.exp(alpha * np.asarray(r)) * light_factor


def connection_probability(
    dist_matrix: np.ndarray,
    t_eff: float,
    mu: float = 3.2,
) -> np.ndarray:
    """Fermi-Dirac style connection probability over hyperbolic distances."""
    temp = max(1e-6, float(t_eff))
    exponent = np.clip((dist_matrix - mu) / temp, -60.0, 60.0)
    return 1.0 / (1.0 + np.exp(exponent))
