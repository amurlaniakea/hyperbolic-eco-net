"""Poincare disk plotting helpers."""

from __future__ import annotations

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

from .geometry import to_poincare_disk


def draw_poincare_boundary(ax: plt.Axes) -> None:
    """Draw the unit circle boundary of the Poincare disk."""
    circle = plt.Circle((0.0, 0.0), 1.0, color="#64748b", fill=False, lw=1.5, ls="--")
    ax.add_patch(circle)
    ax.set_xlim(-1.08, 1.08)
    ax.set_ylim(-1.08, 1.08)
    ax.set_aspect("equal")
    ax.axis("off")


def plot_poincare_ecosystem(
    graph: nx.Graph,
    ax: plt.Axes | None = None,
    title: str = "Poincare Disk Ecosystem",
) -> plt.Axes:
    """Render nodes by tier and active edges on the Poincare disk."""
    if ax is None:
        _, ax = plt.subplots(figsize=(6.5, 6.5))

    draw_poincare_boundary(ax)

    r_vals = np.array([graph.nodes[n]["r"] for n in graph.nodes])
    th_vals = np.array([graph.nodes[n]["theta"] for n in graph.nodes])
    tiers = np.array([graph.nodes[n]["tier"] for n in graph.nodes])
    px, py = to_poincare_disk(r_vals, th_vals)

    for u, v in graph.edges():
        ax.plot([px[u], px[v]], [py[u], py[v]], color="#38bdf8", alpha=0.35, lw=0.9)

    tier_specs = [
        (0, "Solar / Global Hub", "#f59e0b", 130),
        (1, "Regional Nodes", "#22c55e", 55),
        (2, "Peripheral Micro-Nodes", "#a855f7", 24),
    ]
    for tier_id, label, color, size in tier_specs:
        mask = tiers == tier_id
        if np.any(mask):
            ax.scatter(px[mask], py[mask], c=color, s=size, label=label, edgecolors="#0f172a", lw=0.6, zorder=4)

    ax.set_title(title, fontsize=11)
    ax.legend(loc="upper right", fontsize=8, framealpha=0.85)
    return ax
