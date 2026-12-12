from __future__ import annotations

import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib.pyplot as plt

from src.spectra.estimator import estimate_temperature
from src.spectra.locations import find_location
from src.spectra.solar import day_of_year

OUTPUT_DIR = os.path.join("docs", "images")


def plot_city_annual_cycle(city_query: str, dec_normal_c: float, jun_normal_c: float) -> None:
    location = find_location(city_query)
    days = list(range(1, 366))
    daily_means = []
    for day_n in days:
        target_date = date(2026, 1, 1).fromordinal(date(2026, 1, 1).toordinal() + day_n - 1)
        result = estimate_temperature(
            latitude_deg=location.latitude_deg,
            longitude_deg=location.longitude_deg,
            target_date=target_date,
            utc_decimal_hour=12.0 - location.utc_offset_hours,
            altitude_m=location.altitude_m,
            distance_to_coast_km=location.distance_to_coast_km,
            aridity_index=location.aridity_index,
        )
        daily_means.append(result.daily_mean_temperature_c)

    jun_day = day_of_year(date(2026, 6, 15))
    dec_day = day_of_year(date(2026, 12, 15))

    plt.figure(figsize=(9, 5))
    plt.plot(days, daily_means, label="Model (daily mean)")
    plt.scatter([jun_day], [jun_normal_c], color="green", zorder=5, label="June normal (real)")
    plt.scatter([dec_day], [dec_normal_c], color="red", zorder=5, label="December normal (real)")
    plt.scatter([jun_day], [daily_means[jun_day - 1]], color="green", marker="x", zorder=5)
    plt.scatter([dec_day], [daily_means[dec_day - 1]], color="red", marker="x", zorder=5)
    plt.title(f"Modelled Annual Cycle vs. Known Normals: {location.name}, {location.country}")
    plt.xlabel("Day of Year")
    plt.ylabel("Daily Mean Temperature (C)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    safe_name = location.name.lower().replace(" ", "_")
    out_path = os.path.join(OUTPUT_DIR, f"annual_cycle_{safe_name}.png")
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"Saved {out_path}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print('Usage: python scripts/plot_annual_cycle.py "City, Country" <dec_normal_c> <jun_normal_c>')
        sys.exit(1)
    plot_city_annual_cycle(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
