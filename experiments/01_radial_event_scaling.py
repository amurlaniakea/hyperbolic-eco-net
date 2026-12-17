# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Experiment 1: exponential radial growth of area and of the local event rate (analytic, no sampling)."""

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
    rates_noon = event_rate_per_area(radii, t=12.0)
    rates_midnight = event_rate_per_area(radii, t=0.0)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))
    ax1.semilogy(radii, areas, color="#0284c7", lw=2.0, label="A(r) = 2*pi*(cosh(r) - 1)")
    ax1.set_xlabel("Hyperbolic radius r")
    ax1.set_ylabel("Disk area (log scale)")
    ax1.set_title("Exponential area growth with radius")
    ax1.grid(True, alpha=0.3)
    ax1.legend()

    ax2.semilogy(radii, rates_noon, color="#ea580c", lw=2.0, label="Noon (t = 12h, L = 1)")
    ax2.semilogy(radii, rates_midnight, color="#4f46e5", lw=2.0, ls="--", label="Midnight (t = 0h, L = 0)")
    ax2.axvline(1.0, color="#64748b", lw=0.8, ls=":")
    ax2.set_xlabel("Hyperbolic radius r")
    ax2.set_ylabel("Event rate per unit area (log scale)")
    ax2.set_title("Assumed event rate: core follows light, periphery is nocturnal")
    ax2.grid(True, alpha=0.3)
    ax2.legend()

    fig.tight_layout()
    target = out_dir / "01_radial_event_scaling.png"
    fig.savefig(target, dpi=150)
    print(f"Saved: {target}")


if __name__ == "__main__":
    main()
