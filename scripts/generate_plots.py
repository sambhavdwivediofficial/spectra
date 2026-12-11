from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib.pyplot as plt
import numpy as np

from src.spectra import atmosphere, constants as c, geography, solar, transport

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


def plot_heat_transport_comparison() -> None:
    """The single most important result of this project's physics: local
    radiative balance alone (no transport) is drastically wrong at high
    latitudes. This plots both, side by side, across all latitudes.
    """
    latitudes = np.linspace(-89, 89, 90)

    no_transport_c = []
    for lat in latitudes:
        albedo = geography.albedo_for_latitude(lat)
        total = 0.0
        for day in range(1, 366):
            declination = solar.solar_declination_deg(day)
            toa = solar.daily_mean_toa_irradiance_w_m2(lat, day)
            noon_elev = solar.solar_elevation_deg(lat, declination, 0.0)
            trans = atmosphere.clear_sky_transmittance(noon_elev)
            total += toa * trans * (1.0 - albedo)
        annual_mean_absorbed = total / 365.0
        t_k = (annual_mean_absorbed / (c.STEFAN_BOLTZMANN_W_M2_K4 * c.EFFECTIVE_EMISSIVITY)) ** 0.25
        no_transport_c.append(t_k - c.KELVIN_OFFSET_C)

    with_transport_c = [
        transport.annual_mean_temperature_k_for(lat) - c.KELVIN_OFFSET_C for lat in latitudes
    ]

    plt.figure(figsize=(8, 5))
    plt.plot(latitudes, no_transport_c, label="Without heat transport (local balance only)", linestyle="--")
    plt.plot(latitudes, with_transport_c, label="With heat transport (this model)")
    plt.axhline(0, linewidth=0.5, color="gray")
    plt.title("Annual-Mean Temperature by Latitude: Transport vs. No Transport")
    plt.xlabel("Latitude (degrees)")
    plt.ylabel("Annual Mean Temperature (C)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "heat_transport_comparison.png"), dpi=150)
    plt.close()


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    plot_solar_declination_curve()
    plot_altitude_vs_temperature_drop()
    plot_clear_sky_transmittance_vs_elevation()
    plot_heat_transport_comparison()
    print(f"Saved verified reference plots to {OUTPUT_DIR}/")
