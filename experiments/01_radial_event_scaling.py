# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Experiment 1: Exponential radial growth of area and local event density."""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

from eco_hyperbolic.diel_thermodynamics import event_rate_per_area
from eco_hyperbolic.geometry import hyperbolic_area


def main() -> None:
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    radii = np.linspace(0.2, 5.0, 200)
    areas = hyperbolic_area(radii)
    rates_day = event_rate_per_area(radii, t=6.0, lambda_0=0.05, alpha=1.2)
    rates_night = event_rate_per_area(radii, t=0.0, lambda_0=0.05, alpha=1.2)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))

    ax1.semilogy(radii, areas, color="#0284c7", lw=2.0, label="A_H2(r) = 2*pi*(cosh(r) - 1)")
    ax1.set_xlabel("Hyperbolic Radius r")
    ax1.set_ylabel("Cumulative Area (log scale)")
    ax1.set_title("Exponential Area Growth with Radius")
    ax1.grid(True, alpha=0.3)
    ax1.legend()

    ax2.semilogy(radii, rates_day, color="#ea580c", lw=2.0, label="Daytime (t = 6h, L = 1)")
    ax2.semilogy(radii, rates_night, color="#4f46e5", lw=2.0, ls="--", label="Nighttime (t = 0h, L = 0)")
    ax2.set_xlabel("Hyperbolic Radius r")
    ax2.set_ylabel("Event Rate per Unit Area (log scale)")
    ax2.set_title("Radial Event Density: Core vs. Periphery")
    ax2.grid(True, alpha=0.3)
    ax2.legend()

    fig.tight_layout()
    target = out_dir / "01_radial_event_scaling.png"
    fig.savefig(target, dpi=150)
    print(f"Saved: {target}")


if __name__ == "__main__":
    main()
