# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Experiment 4: where does the giant component appear? S1/N versus a constant threshold mu.

Sweeps mu at night temperature (T_eff = T_min) and at noon temperature (T_eff = T_min + delta_T),
with the layout fixed per seed, to locate the connectivity transition and compare it with the
values mu_night and mu_night + mu_amplitude used by the day/night model.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from eco_hyperbolic.network_dynamics import build_ecosystem_layout, giant_component_fraction, sample_diel_graph

N_LAYOUTS = 30
N_NODES = 75
MU_GRID = np.linspace(0.0, 5.0, 41)
T_NIGHT, T_NOON = 0.25, 1.35


def sweep(t_hour: float) -> tuple[np.ndarray, np.ndarray]:
    vals = np.zeros((N_LAYOUTS, len(MU_GRID)))
    for k in range(N_LAYOUTS):
        layout = build_ecosystem_layout(n_total=N_NODES, seed=k)
        rng = np.random.default_rng(2000 + k)
        for j, mu in enumerate(MU_GRID):
            vals[k, j] = giant_component_fraction(sample_diel_graph(layout, t=t_hour, rng=rng, mu=float(mu)))
    return vals.mean(axis=0), vals.std(axis=0)


def main() -> None:
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    for hour, temp, color, label in ((0.0, T_NIGHT, "#4f46e5", f"Night (T = {T_NIGHT})"), (12.0, T_NOON, "#ea580c", f"Noon (T = {T_NOON})")):
        mean, std = sweep(hour)
        ax.plot(MU_GRID, mean, color=color, lw=2.0, label=label)
        ax.fill_between(MU_GRID, mean - std, np.minimum(mean + std, 1.0), color=color, alpha=0.2)
        half = MU_GRID[np.argmax(mean >= 0.5)] if np.any(mean >= 0.5) else float("nan")
        print(f"{label}: S1/N >= 0.5 from mu = {half:.2f}")
    ax.axvline(2.15, color="#64748b", ls=":", lw=1.0)
    ax.axvline(3.5, color="#64748b", ls=":", lw=1.0)
    ax.text(2.17, 0.04, "mu_night", fontsize=8)
    ax.text(3.52, 0.04, "mu_noon", fontsize=8)
    ax.set_xlabel("Threshold mu (constant)")
    ax.set_ylabel("Giant component S1/N")
    ax.set_title(f"Connectivity transition ({N_LAYOUTS} layouts, N = {N_NODES})")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="lower right")
    fig.tight_layout()
    target = out_dir / "04_percolation_sweep.png"
    fig.savefig(target, dpi=150)
    print(f"Saved: {target}")


if __name__ == "__main__":
    main()
