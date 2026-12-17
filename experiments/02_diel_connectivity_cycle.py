# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Experiment 2: day/night effect on density and giant component, averaged over many layouts.

Each hour of two days is sampled on N_LAYOUTS independent layouts (one graph per layout and hour);
lines are means and bands are +-1 standard deviation across layouts.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

from eco_hyperbolic.diel_thermodynamics import effective_temperature, interaction_reach, solar_luminosity
from eco_hyperbolic.network_dynamics import build_ecosystem_layout, giant_component_fraction, sample_diel_graph

N_LAYOUTS = 30
N_NODES = 75


def main() -> None:
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    hours = np.linspace(0.0, 48.0, 97)
    density = np.zeros((N_LAYOUTS, len(hours)))
    giant = np.zeros_like(density)
    for k in range(N_LAYOUTS):
        layout = build_ecosystem_layout(n_total=N_NODES, seed=k)
        rng = np.random.default_rng(1000 + k)
        for j, h in enumerate(hours):
            g = sample_diel_graph(layout, t=float(h), rng=rng)
            density[k, j] = nx.density(g)
            giant[k, j] = giant_component_fraction(g)

    lums = solar_luminosity(hours)
    temps = effective_temperature(hours)
    mus = interaction_reach(hours)

    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(9.5, 8.6), sharex=True)
    ax1.plot(hours, lums, color="#eab308", lw=2.0, label="L(t)")
    ax1.plot(hours, temps, color="#dc2626", lw=1.8, ls="--", label="T_eff(t)")
    ax1.plot(hours, mus, color="#0d9488", lw=1.8, ls=":", label="mu(t)")
    ax1.set_title(f"Diel forcing and connectivity over 48 h ({N_LAYOUTS} layouts, N = {N_NODES})")
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc="upper right")

    for ax, data, color, label in (
        (ax2, density, "#0d9488", "Edge density"),
        (ax3, giant, "#2563eb", "Giant component S1/N"),
    ):
        mean, std = data.mean(axis=0), data.std(axis=0)
        ax.plot(hours, mean, color=color, lw=2.0, label=label)
        ax.fill_between(hours, mean - std, np.minimum(mean + std, 1.0), color=color, alpha=0.2)
        ax.grid(True, alpha=0.3)
        ax.legend(loc="upper right")
    ax3.set_ylim(0.75, 1.06)
    ax3.set_xlabel("Time (hours)")

    fig.tight_layout()
    target = out_dir / "02_diel_connectivity_cycle.png"
    fig.savefig(target, dpi=150)
    print(f"Saved: {target}")
    night_idx, noon_idx = np.argmin(np.abs(hours - 0.0)), np.argmin(np.abs(hours - 12.0))
    print(f"density midnight={density[:, night_idx].mean():.3f} noon={density[:, noon_idx].mean():.3f}")
    print(f"S1/N   midnight={giant[:, night_idx].mean():.3f} noon={giant[:, noon_idx].mean():.3f}")


if __name__ == "__main__":
    main()
