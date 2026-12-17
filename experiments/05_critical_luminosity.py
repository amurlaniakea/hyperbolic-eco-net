# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Experiment 5: connectivity transition along the morning light ramp, for several network sizes.

Sweeps L in [0, 1] (morning branch, t = 6 + 24/(2 pi) * arcsin(L)) with the full day/night model
(T_eff, mu(t) and hub boost all driven by L) and, for N = 75, 150, 300, records over many layouts:
  * S1/N, the giant-component fraction;
  * chi, the susceptibility of the finite clusters, sum(s^2)/sum(s) without the largest one.
It also records the fraction of isolated nodes. If chi peaks inside (0, 1) there is a size-dependent
transition; if its maximum sits at the boundary the connectivity changes smoothly and there is no
critical luminosity. In finite networks chi only peaks, it never diverges.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from eco_hyperbolic.network_dynamics import (
    build_ecosystem_layout,
    finite_cluster_susceptibility,
    giant_component_fraction,
    sample_diel_graph,
)

SIZES = (75, 150, 300)
N_LAYOUTS = 30
L_GRID = np.linspace(0.0, 1.0, 41)


def hour_from_luminosity(lum: float, sunrise: float = 6.0, period: float = 24.0) -> float:
    """Morning hour at which L(t) = lum (inverse of the rising branch of the sine)."""
    return sunrise + period / (2.0 * np.pi) * float(np.arcsin(np.clip(lum, 0.0, 1.0)))


def sweep(n_nodes: int) -> dict[str, list[float]]:
    s1 = np.zeros((N_LAYOUTS, len(L_GRID)))
    chi = np.zeros_like(s1)
    iso = np.zeros_like(s1)
    for k in range(N_LAYOUTS):
        layout = build_ecosystem_layout(n_total=n_nodes, seed=k)
        rng = np.random.default_rng(3000 + k)
        for j, lum in enumerate(L_GRID):
            graph = sample_diel_graph(layout, t=hour_from_luminosity(lum), rng=rng)
            s1[k, j] = giant_component_fraction(graph)
            chi[k, j] = finite_cluster_susceptibility(graph)
            iso[k, j] = sum(1 for _, deg in graph.degree() if deg == 0) / n_nodes
    chi_mean = chi.mean(axis=0)
    idx = int(np.argmax(chi_mean))
    l_crit = float(L_GRID[idx])
    return {
        "isolated_fraction_night": float(iso[:, 0].mean()),
        "isolated_fraction_noon": float(iso[:, -1].mean()),
        "chi_peak_interior": bool(0 < idx < len(L_GRID) - 1),
        "S1_mean": s1.mean(axis=0).tolist(),
        "S1_std": s1.std(axis=0).tolist(),
        "chi_mean": chi_mean.tolist(),
        "L_crit": l_crit,
        "hour_crit": round(hour_from_luminosity(l_crit), 2),
    }


def main() -> None:
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {"L": L_GRID.tolist(), "n_layouts": N_LAYOUTS, "series": {str(n): sweep(n) for n in SIZES}}
    (out_dir / "05_critical_luminosity.json").write_text(json.dumps(results, indent=1), encoding="utf-8")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 7.4), sharex=True)
    for (n_str, data), color in zip(results["series"].items(), ("#2563eb", "#059669", "#d97706")):
        s1, std = np.array(data["S1_mean"]), np.array(data["S1_std"])
        ax1.plot(L_GRID, s1, color=color, lw=2.0, label=f"N = {n_str}")
        ax1.fill_between(L_GRID, np.clip(s1 - std, 0, 1), np.clip(s1 + std, 0, 1), color=color, alpha=0.15)
        ax2.plot(L_GRID, data["chi_mean"], color=color, lw=2.0, label=f"N = {n_str}")
        verdict = f"peak at L={data['L_crit']:.2f} (~{data['hour_crit']:.1f} h)" if data["chi_peak_interior"] else "no interior peak"
        print(f"N={n_str}: chi {verdict}; S1/N night={s1[0]:.3f} noon={s1[-1]:.3f}; isolated nodes night={data['isolated_fraction_night']:.3f} noon={data['isolated_fraction_noon']:.3f}")
    ax1.set_ylabel("Giant component S1/N")
    ax1.set_title(f"Connectivity along the morning light ramp ({N_LAYOUTS} layouts per size)")
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc="lower right", fontsize=8)
    ax2.set_xlabel("Luminosity L (0 = night, 1 = noon)")
    ax2.set_ylabel("Finite-cluster susceptibility chi")
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(out_dir / "05_critical_luminosity.png", dpi=150)
    print("Saved: outputs/05_critical_luminosity.png and .json")


if __name__ == "__main__":
    main()
