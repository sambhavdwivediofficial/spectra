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
    ValidationCase("London, UK", date(2026, 6, 15), 16.0, "UK Met Office / climate-data aggregators, June normal"),
    ValidationCase("Oslo, Norway", date(2026, 6, 15), 15.5, "yr.no / climate-data aggregators, June normal"),
    ValidationCase("New York, USA", date(2026, 6, 15), 22.0, "NOAA/NWS, June normal (Central Park)"),
    ValidationCase("Singapore, Singapore", date(2026, 6, 15), 28.5, "Meteorological Service Singapore, June normal"),
]


def run_validation() -> None:
    print(f"{'Location':<20}{'Model (C)':>12}{'Real (C)':>12}{'Error (C)':>12}")
    print("-" * 56)

    total_abs_error = 0.0
    for case in VALIDATION_CASES:
        location = find_location(case.city_query)
        result = estimate_temperature(
            latitude_deg=location.latitude_deg,
            longitude_deg=location.longitude_deg,
            target_date=case.target_date,
            utc_decimal_hour=12.0 - location.utc_offset_hours,  # local solar-noon-ish UTC hour
            altitude_m=location.altitude_m,
        )
        error = result.daily_mean_temperature_c - case.known_mean_temp_c
        total_abs_error += abs(error)
        print(
            f"{location.name:<20}{result.daily_mean_temperature_c:>12.2f}"
            f"{case.known_mean_temp_c:>12.2f}{error:>12.2f}"
        )

    mean_abs_error = total_abs_error / len(VALIDATION_CASES)
    print("-" * 56)
    print(f"Mean Absolute Error: {mean_abs_error:.2f} C across {len(VALIDATION_CASES)} locations")
    print("\nA large, consistently same-direction error (e.g. always too cold)")
    print("points at the tuning constants (EFFECTIVE_EMISSIVITY, albedo curve)")
    print("in src/spectra/constants.py, not at a bug in the formulas themselves.")


if __name__ == "__main__":
    run_validation()
