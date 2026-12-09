"""Generates the verified reference plots embedded in docs/MATH.md.

Run from the project root:
    python scripts/generate_plots.py
"""

from __future__ import annotations

import os

import matplotlib.pyplot as plt
import numpy as np

from src.spectra import atmosphere, solar

OUTPUT_DIR = os.path.join("docs", "images")


def plot_solar_declination_curve() -> None:
    days = np.arange(1, 366)
    declinations = [solar.solar_declination_deg(int(n)) for n in days]

    plt.figure(figsize=(8, 4))
    plt.plot(days, declinations)
    plt.axhline(0, linewidth=0.8)
    plt.title("Solar Declination Over One Year")
    plt.xlabel("Day of Year")
    plt.ylabel("Declination (degrees)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "solar_declination.png"), dpi=150)
    plt.close()


def plot_altitude_vs_temperature_drop() -> None:
    altitudes_m = np.linspace(0, 8000, 100)
    drops_c = [atmosphere.lapse_rate_adjustment_c(a) for a in altitudes_m]

    plt.figure(figsize=(8, 4))
    plt.plot(altitudes_m / 1000.0, drops_c)
    plt.title("Standard Atmospheric Lapse Rate: Temperature Drop vs. Altitude")
    plt.xlabel("Altitude (km)")
    plt.ylabel("Temperature Drop (C)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "altitude_lapse_rate.png"), dpi=150)
    plt.close()


def plot_clear_sky_transmittance_vs_elevation() -> None:
    elevations_deg = np.linspace(1, 90, 100)
    transmittances = [atmosphere.clear_sky_transmittance(e) for e in elevations_deg]

    plt.figure(figsize=(8, 4))
    plt.plot(elevations_deg, transmittances)
    plt.title("Clear-Sky Atmospheric Transmittance vs. Solar Elevation")
    plt.xlabel("Solar Elevation (degrees)")
    plt.ylabel("Transmittance (fraction)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "clear_sky_transmittance.png"), dpi=150)
    plt.close()


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    plot_solar_declination_curve()
    plot_altitude_vs_temperature_drop()
    plot_clear_sky_transmittance_vs_elevation()
    print(f"Saved verified reference plots to {OUTPUT_DIR}/")
