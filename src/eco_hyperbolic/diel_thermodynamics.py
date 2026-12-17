# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Diel luminosity cycle, effective temperature, interaction reach and connection probabilities.

Convention (shared with docs/index.html): sunrise at 06:00, solar noon at 12:00, L(t) = 0 from 18:00 to 06:00.
"""

from __future__ import annotations

import numpy as np


def solar_luminosity(
    t: np.ndarray | float,
    day_period: float = 24.0,
    sunrise_hour: float = 6.0,
) -> np.ndarray | float:
    """Normalized solar luminosity L(t) in [0, 1]: max(0, sin(2*pi*(t - sunrise)/period))."""
    phase = 2.0 * np.pi * ((np.asarray(t) - sunrise_hour) / day_period)
    val = np.maximum(0.0, np.sin(phase))
    return float(val) if np.ndim(t) == 0 else val


def effective_temperature(
    t: np.ndarray | float,
    t_min: float = 0.25,
    delta_t: float = 1.10,
    day_period: float = 24.0,
    sunrise_hour: float = 6.0,
) -> np.ndarray | float:
    """Effective temperature T_eff(t) = T_min + delta_T * L(t)."""
    lum = solar_luminosity(t, day_period=day_period, sunrise_hour=sunrise_hour)
    return t_min + delta_t * lum


def interaction_reach(
    t: np.ndarray | float,
    mu_night: float = 2.15,
    mu_amplitude: float = 1.35,
    day_period: float = 24.0,
    sunrise_hour: float = 6.0,
) -> np.ndarray | float:
    """Interaction-reach threshold mu(t) = mu_night + mu_amplitude * L(t) (wider reach by day)."""
    lum = solar_luminosity(t, day_period=day_period, sunrise_hour=sunrise_hour)
    return mu_night + mu_amplitude * lum


def event_rate_per_area(
    r: np.ndarray | float,
    t: np.ndarray | float,
    lambda_0: float = 0.035,
    alpha: float = 0.85,
    day_period: float = 24.0,
    sunrise_hour: float = 6.0,
) -> np.ndarray | float:
    """Local micro-event rate per hyperbolic unit area: lambda_0 * exp(alpha r) * Phi(L, r).

    Phi is piecewise (an assumption, not a derived law): core (r < 1) follows the light,
    the periphery keeps a nocturnal baseline. Same definition as docs/index.html.
    """
    lum = solar_luminosity(t, day_period=day_period, sunrise_hour=sunrise_hour)
    r_arr = np.asarray(r, dtype=float)
    phi = np.where(r_arr < 1.0, 0.15 + 1.35 * lum, 0.65 + 0.55 * (1.0 - 0.5 * lum))
    return lambda_0 * np.exp(alpha * r_arr) * phi


def connection_probability(
    dist_matrix: np.ndarray,
    t_eff: float,
    mu: np.ndarray | float = 3.2,
    t_floor: float = 0.08,
) -> np.ndarray:
    """Fermi-Dirac connection probability 1 / (1 + exp((x_ij - mu) / T)).

    Note: this uses (x - mu)/T, without the factor 1/2 of the usual random-hyperbolic-graph
    convention (x - R)/(2T), so T here is not directly comparable with the temperature in the
    literature. mu may be a scalar or a matrix.
    """
    temp = max(t_floor, float(t_eff))
    exponent = np.clip((dist_matrix - mu) / temp, -60.0, 60.0)
    return 1.0 / (1.0 + np.exp(exponent))
