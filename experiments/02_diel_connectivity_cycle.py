# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Experiment 2: Effect of day/night cycle on network connectivity and giant component."""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

from eco_hyperbolic.diel_thermodynamics import effective_temperature, solar_luminosity
from eco_hyperbolic.network_dynamics import build_ecosystem_layout, sample_diel_graph


def main() -> None:
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    layout = build_ecosystem_layout(n_total=90, r_max=3.8, alpha=1.0, seed=42)
    rng = np.random.default_rng(123)
    hours = np.linspace(0.0, 48.0, 97)

    lums = [solar_luminosity(h) for h in hours]
    temps = [effective_temperature(h) for h in hours]
    densities: list[float] = []
    gcc_fracs: list[float] = []

    n_nodes = len(layout["r"])
    for h in hours:
        g = sample_diel_graph(layout, t=float(h), mu=3.1, rng=rng)
        densities.append(nx.density(g))
        if g.number_of_nodes() > 0:
            gcc = max(nx.connected_components(g), key=len)
            gcc_fracs.append(len(gcc) / n_nodes)
        else:
            gcc_fracs.append(0.0)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.5, 6.2), sharex=True)

    ax1.plot(hours, lums, color="#eab308", lw=2.0, label="Solar Luminosity L(t)")
    ax1.plot(hours, temps, color="#dc2626", lw=1.8, ls="--", label="Effective Temp T_eff(t)")
    ax1.set_ylabel("Normalized / Temp")
    ax1.set_title("Diel Forcing and Ecosystem Connectivity over 48h")
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc="upper right")

    ax2.plot(hours, gcc_fracs, color="#2563eb", lw=2.0, label="Giant Component Fraction S_1/N")
    ax2.plot(hours, densities, color="#0d9488", lw=1.8, label="Edge Density")
    ax2.set_xlabel("Time (hours)")
    ax2.set_ylabel("Network Metric")
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc="upper right")

    fig.tight_layout()
    target = out_dir / "02_diel_connectivity_cycle.png"
    fig.savefig(target, dpi=150)
    print(f"Saved: {target}")


if __name__ == "__main__":
    main()
