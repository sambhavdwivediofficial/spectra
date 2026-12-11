from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.spectra.estimator import estimate_temperature
from src.spectra.locations import find_location


@dataclass(frozen=True)
class ValidationCase:
    city_query: str
    target_date: date
    known_mean_temp_c: float
    source_note: str


# Approximate long-term June climate normals (mean = (avg high + avg low) / 2),
# independently published by national meteorological services and climate-data
# aggregators as of late 2026. Verify against your own source before relying
# on these for anything beyond rough sanity-checking.
VALIDATION_CASES = [
    ValidationCase("Delhi, India", date(2026, 6, 15), 35.0, "IMD / climate-data aggregators, June normal"),
    ValidationCase("Mumbai, India", date(2026, 6, 15), 29.0, "IMD / climate-data aggregators, June normal"),
    ValidationCase("Dubai, UAE", date(2026, 6, 15), 34.0, "NCM / climate-data aggregators, June normal"),
    ValidationCase("London, UK", date(2026, 6, 15), 16.0, "UK Met Office / climate-data aggregators, June normal"),
    ValidationCase("Oslo, Norway", date(2026, 6, 15), 15.5, "yr.no / climate-data aggregators, June normal"),
    ValidationCase("New York, USA", date(2026, 6, 15), 22.0, "NOAA/NWS, June normal (Central Park)"),
    ValidationCase("Singapore, Singapore", date(2026, 6, 15), 28.5, "Meteorological Service Singapore, June normal"),
    ValidationCase("Tokyo, Japan", date(2026, 6, 15), 22.0, "JMA / climate-data aggregators, June normal"),
    ValidationCase("Moscow, Russia", date(2026, 6, 15), 17.5, "climate-data aggregators, June normal"),
    ValidationCase("Nairobi, Kenya", date(2026, 6, 15), 18.0, "Kenya Met Dept / climate-data aggregators, June normal"),
    # Southern Hemisphere — June is winter here, a genuine test of sign handling.
    ValidationCase("Cape Town, South Africa", date(2026, 6, 15), 13.7, "SA Weather Service / climate-data aggregators, June (winter) normal"),
    ValidationCase("Sydney, Australia", date(2026, 6, 15), 13.5, "Australian BOM, June (winter) normal"),
    ValidationCase("Reykjavik, Iceland", date(2026, 6, 15), 9.5, "Icelandic Met Office / climate-data aggregators, June normal"),
]


def run_validation() -> None:
    print(f"{'Location':<24}{'Model (C)':>12}{'Real (C)':>12}{'Error (C)':>12}")
    print("-" * 60)

    total_abs_error = 0.0
    for case in VALIDATION_CASES:
        location = find_location(case.city_query)
        result = estimate_temperature(
            latitude_deg=location.latitude_deg,
            longitude_deg=location.longitude_deg,
            target_date=case.target_date,
            utc_decimal_hour=12.0 - location.utc_offset_hours,
            altitude_m=location.altitude_m,
            distance_to_coast_km=location.distance_to_coast_km,
            aridity_index=location.aridity_index,
        )
        error = result.daily_mean_temperature_c - case.known_mean_temp_c
        total_abs_error += abs(error)
        print(
            f"{location.name + ', ' + location.country:<24}{result.daily_mean_temperature_c:>12.2f}"
            f"{case.known_mean_temp_c:>12.2f}{error:>12.2f}"
        )

    mean_abs_error = total_abs_error / len(VALIDATION_CASES)
    print("-" * 60)
    print(f"Mean Absolute Error: {mean_abs_error:.2f} C across {len(VALIDATION_CASES)} locations")
    print("\nCheck Cape Town and Sydney specifically — they are winter cases in")
    print("the Southern Hemisphere. If they come out COLDER than tropical/")
    print("Northern-summer cities, the declination/day-length sign logic is")
    print("working correctly for negative latitudes.")


if __name__ == "__main__":
    run_validation()
