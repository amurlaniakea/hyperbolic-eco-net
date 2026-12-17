# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Poincare disk plotting helpers with orthogonal geodesic arcs."""

from __future__ import annotations

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

from .geometry import to_poincare_disk

def hyperbolic_geodesic_points(p1: tuple[float, float], p2: tuple[float, float], n_pts: int = 48) -> tuple[np.ndarray, np.ndarray]:
    """Points of the Poincare-disk geodesic between p1 and p2 (circular arc orthogonal to the unit circle, or a diameter)."""
    x1, y1 = float(p1[0]), float(p1[1])
    x2, y2 = float(p2[0]), float(p2[1])
    cross = x1 * y2 - y1 * x2
    r1_sq, r2_sq = x1 * x1 + y1 * y1, x2 * x2 + y2 * y2
    if abs(cross) < 1e-9 or np.hypot(x1 - x2, y1 - y2) < 1e-12:
        t = np.linspace(0.0, 1.0, n_pts)
        return (1.0 - t) * x1 + t * x2, (1.0 - t) * y1 + t * y2
    denom = 2.0 * cross
    cx = ((1.0 + r1_sq) * y2 - (1.0 + r2_sq) * y1) / denom
    cy = ((1.0 + r2_sq) * x1 - (1.0 + r1_sq) * x2) / denom
    rad = np.hypot(x1 - cx, y1 - cy)
    a1 = np.arctan2(y1 - cy, x1 - cx)
    a2 = np.arctan2(y2 - cy, x2 - cx)
    diff = (a2 - a1 + np.pi) % (2.0 * np.pi) - np.pi
    angles = a1 + diff * np.linspace(0.0, 1.0, n_pts)
    return cx + rad * np.cos(angles), cy + rad * np.sin(angles)

def draw_poincare_boundary(ax: plt.Axes) -> None:
    circle = plt.Circle((0.0, 0.0), 1.0, color="#64748b", fill=False, lw=1.5, ls="--")
    ax.add_patch(circle)
    ax.set_xlim(-1.08, 1.08)
    ax.set_ylim(-1.08, 1.08)
    ax.set_aspect("equal")
    ax.axis("off")

def plot_poincare_ecosystem(graph: nx.Graph, ax: plt.Axes | None = None, title: str = "Poincare Disk Ecosystem") -> plt.Axes:
    if ax is None:
        _, ax = plt.subplots(figsize=(6.5, 6.5))
    draw_poincare_boundary(ax)
    r_vals = np.array([graph.nodes[n]["r"] for n in graph.nodes])
    th_vals = np.array([graph.nodes[n]["theta"] for n in graph.nodes])
    tiers = np.array([graph.nodes[n]["tier"] for n in graph.nodes])
    px, py = to_poincare_disk(r_vals, th_vals)
    for u, v in graph.edges():
        gx, gy = hyperbolic_geodesic_points((px[u], py[u]), (px[v], py[v]))
        ax.plot(gx, gy, color="#38bdf8", alpha=0.4, lw=0.95)
    tier_specs = [(0, "Solar / Global Hub", "#f59e0b", 130), (1, "Regional Nodes", "#22c55e", 55), (2, "Peripheral Micro-Nodes", "#a855f7", 24)]
    for tier_id, label, color, size in tier_specs:
        mask = tiers == tier_id
        if np.any(mask):
            ax.scatter(px[mask], py[mask], c=color, s=size, label=label, edgecolors="#0f172a", lw=0.6, zorder=4)
    ax.set_title(title, fontsize=11)
    ax.legend(loc="upper right", fontsize=8, framealpha=0.85)
    return ax
