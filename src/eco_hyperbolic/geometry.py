# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Hyperbolic geometry utilities on H^2 (Poincare disk)."""

from __future__ import annotations

import numpy as np


def hyperbolic_area(radius: np.ndarray | float) -> np.ndarray | float:
    """Area of a hyperbolic disk of radius R with curvature K = -1: 2*pi*(cosh(R) - 1)."""
    return 2.0 * np.pi * (np.cosh(radius) - 1.0)


def angular_distance(theta_1: np.ndarray | float, theta_2: np.ndarray | float) -> np.ndarray | float:
    """Shortest angular separation in [0, pi] on the circle (angles need not be wrapped)."""
    delta = np.abs(np.asarray(theta_1) - np.asarray(theta_2)) % (2.0 * np.pi)
    return np.pi - np.abs(np.pi - delta)


def hyperbolic_distance(
    r_1: np.ndarray,
    theta_1: np.ndarray,
    r_2: np.ndarray,
    theta_2: np.ndarray,
) -> np.ndarray:
    """Hyperbolic distance x_ij via hyperbolic law of cosines for K = -1."""
    d_theta = angular_distance(theta_1, theta_2)
    arg = (
        np.cosh(r_1) * np.cosh(r_2)
        - np.sinh(r_1) * np.sinh(r_2) * np.cos(d_theta)
    )
    return np.arccosh(np.maximum(1.0, arg))


def to_poincare_disk(r: np.ndarray, theta: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Map polar hyperbolic coordinates (r, theta) to Euclidean Poincare disk (x, y)."""
    rho = np.tanh(0.5 * r)
    return rho * np.cos(theta), rho * np.sin(theta)


def sample_exponential_radii(
    n_nodes: int,
    r_max: float,
    alpha: float = 1.0,
    rng: np.random.Generator | None = None,
    r_min: float = 0.0,
) -> np.ndarray:
    """Sample radii in [r_min, r_max] with density proportional to sinh(alpha * r).

    Inverse-transform sampling: F(r) = (cosh(alpha r) - cosh(alpha r_min)) / (cosh(alpha r_max) - cosh(alpha r_min)).
    """
    if not 0.0 <= r_min < r_max:
        raise ValueError("require 0 <= r_min < r_max")
    gen = rng if rng is not None else np.random.default_rng()
    u = gen.uniform(0.0, 1.0, size=n_nodes)
    c_min = np.cosh(alpha * r_min)
    c_max = np.cosh(alpha * r_max)
    arg = c_min + u * (c_max - c_min)
    return np.arccosh(np.maximum(1.0, arg)) / alpha
