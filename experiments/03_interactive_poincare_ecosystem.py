# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Experiment 3: Interactive Poincare disk visualization with diel time slider."""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
import numpy as np

from eco_hyperbolic.diel_thermodynamics import effective_temperature, solar_luminosity
from eco_hyperbolic.network_dynamics import build_ecosystem_layout, sample_diel_graph
from eco_hyperbolic.viz import plot_poincare_ecosystem


def main() -> None:
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    layout = build_ecosystem_layout(n_total=85, r_max=3.8, alpha=1.0, seed=42)
    rng = np.random.default_rng(7)

    fig, ax = plt.subplots(figsize=(7.2, 7.6))
    plt.subplots_adjust(bottom=0.16)

    init_t = 12.0
    g0 = sample_diel_graph(layout, t=init_t, mu=3.1, rng=rng)
    plot_poincare_ecosystem(
        g0,
        ax=ax,
        title=f"t = {init_t:.1f}h | L={solar_luminosity(init_t):.2f} | T_eff={effective_temperature(init_t):.2f}",
    )
    fig.savefig(out_dir / "03_poincare_snapshot_12h.png", dpi=150)

    slider_ax = plt.axes([0.18, 0.05, 0.64, 0.035])
    time_slider = Slider(ax=slider_ax, label="Hour (0-24h)", valmin=0.0, valmax=24.0, valinit=init_t)

    def on_time_change(val: float) -> None:
        ax.clear()
        g_t = sample_diel_graph(layout, t=float(val), mu=3.1, rng=rng)
        lum_v = solar_luminosity(val)
        temp_v = effective_temperature(val)
        plot_poincare_ecosystem(
            g_t,
            ax=ax,
            title=f"t = {val:.1f}h | L={lum_v:.2f} | T_eff={temp_v:.2f} | Edges={g_t.number_of_edges()}",
        )
        fig.canvas.draw_idle()

    time_slider.on_changed(on_time_change)
    plt.show()


if __name__ == "__main__":
    main()
