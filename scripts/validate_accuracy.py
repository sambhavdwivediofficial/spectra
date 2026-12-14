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


# Approximate climate normals (mean = (avg high + avg low) / 2), independently
# published by national meteorological services and climate-data aggregators
# as of late 2026. Verify against your own source before relying on these
# for anything beyond rough sanity-checking.
VALIDATION_CASES = [
    # --- June ---
    ValidationCase("Delhi, India", date(2026, 6, 15), 35.0, "IMD, June normal"),
    ValidationCase("Mumbai, India", date(2026, 6, 15), 29.0, "IMD, June normal"),
    ValidationCase("Dubai, UAE", date(2026, 6, 15), 34.0, "NCM, June normal"),
    ValidationCase("London, UK", date(2026, 6, 15), 16.0, "UK Met Office, June normal"),
    ValidationCase("Oslo, Norway", date(2026, 6, 15), 15.5, "yr.no, June normal"),
    ValidationCase("New York, USA", date(2026, 6, 15), 22.0, "NOAA/NWS, June normal"),
    ValidationCase("Singapore, Singapore", date(2026, 6, 15), 28.5, "Met Service Singapore, June normal"),
    ValidationCase("Tokyo, Japan", date(2026, 6, 15), 22.0, "JMA, June normal"),
    ValidationCase("Moscow, Russia", date(2026, 6, 15), 17.5, "climate aggregators, June normal"),
    ValidationCase("Nairobi, Kenya", date(2026, 6, 15), 18.0, "Kenya Met Dept, June normal"),
    ValidationCase("Cape Town, South Africa", date(2026, 6, 15), 13.7, "SA Weather Service, June (winter) normal"),
    ValidationCase("Sydney, Australia", date(2026, 6, 15), 13.5, "Australian BOM, June (winter) normal"),
    ValidationCase("Reykjavik, Iceland", date(2026, 6, 15), 9.5, "Icelandic Met Office, June normal"),
    # --- December (held-out season check; see docs/WHITEPAPER.md, section 10) ---
    ValidationCase("Delhi, India", date(2026, 12, 15), 16.5, "IMD, December normal"),
    ValidationCase("Mumbai, India", date(2026, 12, 15), 26.0, "IMD, December normal"),
    ValidationCase("Dubai, UAE", date(2026, 12, 15), 22.0, "NCM, December normal"),
    ValidationCase("London, UK", date(2026, 12, 15), 5.5, "UK Met Office, December normal"),
    ValidationCase("Oslo, Norway", date(2026, 12, 15), -2.5, "yr.no, December normal"),
    ValidationCase("New York, USA", date(2026, 12, 15), 4.0, "NOAA/NWS, December normal"),
    ValidationCase("Singapore, Singapore", date(2026, 12, 15), 26.8, "NEA Singapore, December normal"),
    ValidationCase("Tokyo, Japan", date(2026, 12, 15), 9.0, "JMA, December normal"),
    ValidationCase("Moscow, Russia", date(2026, 12, 15), -6.0, "climate aggregators, December normal"),
    ValidationCase("Nairobi, Kenya", date(2026, 12, 15), 19.5, "Kenya Met Dept, December normal"),
    ValidationCase("Cape Town, South Africa", date(2026, 12, 15), 20.0, "SA Weather Service, December (summer) normal"),
    ValidationCase("Sydney, Australia", date(2026, 12, 15), 22.0, "Australian BOM, December (summer) normal"),
    ValidationCase("Reykjavik, Iceland", date(2026, 12, 15), 0.0, "Icelandic Met Office, December normal"),
    ValidationCase("Rome, Italy", date(2026, 6, 15), 23.0, "climate aggregators, June normal"),
    ValidationCase("Beijing, China", date(2026, 6, 15), 25.0, "China Meteorological Administration, June normal"),
    ValidationCase("Chicago, USA", date(2026, 6, 15), 21.4, "NOAA/NWS, June normal"),
    ValidationCase("Riyadh, Saudi Arabia", date(2026, 6, 15), 35.2, "Saudi NCM / JMA normals, June normal"),
    ValidationCase("Lagos, Nigeria", date(2026, 6, 15), 26.0, "NiMet / climate aggregators, June normal"),
    ValidationCase("Vancouver, Canada", date(2026, 6, 15), 17.0, "Environment Canada, June normal"),
    ValidationCase("Buenos Aires, Argentina", date(2026, 6, 15), 11.0, "SMN Argentina, June (winter) normal"),
    ValidationCase("Lima, Peru", date(2026, 6, 15), 18.0, "SENAMHI Peru, June (winter) normal"),
    ValidationCase("Denver, USA", date(2026, 6, 15), 18.5, "NOAA/NWS, June normal"),
    ValidationCase("Ulaanbaatar, Mongolia", date(2026, 6, 15), 16.3, "JMA climatological normals, June normal"),
    ValidationCase("Rome, Italy", date(2026, 12, 15), 8.0, "climate aggregators, December normal"),
    ValidationCase("Beijing, China", date(2026, 12, 15), -1.5, "China Meteorological Administration, December normal"),
    ValidationCase("Chicago, USA", date(2026, 12, 15), -0.8, "NOAA/NWS, December normal"),
    ValidationCase("Riyadh, Saudi Arabia", date(2026, 12, 15), 15.0, "Saudi NCM / JMA normals, December normal"),
    ValidationCase("Lagos, Nigeria", date(2026, 12, 15), 27.5, "NiMet / climate aggregators, December normal"),
    ValidationCase("Vancouver, Canada", date(2026, 12, 15), 4.5, "Environment Canada, December normal"),
    ValidationCase("Buenos Aires, Argentina", date(2026, 12, 15), 23.0, "SMN Argentina, December (summer) normal"),
    ValidationCase("Lima, Peru", date(2026, 12, 15), 22.0, "SENAMHI Peru, December (summer) normal"),
    ValidationCase("Denver, USA", date(2026, 12, 15), 0.0, "NOAA/NWS, December normal"),
    ValidationCase("Ulaanbaatar, Mongolia", date(2026, 12, 15), -19.0, "JMA climatological normals, December normal"),
]


def run_validation() -> None:
    print(f"{'Location':<24}{'Date':>12}{'Model (C)':>12}{'Real (C)':>12}{'Error (C)':>12}")
    print("-" * 72)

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
            f"{location.name + ', ' + location.country:<24}{str(case.target_date):>12}"
            f"{result.daily_mean_temperature_c:>12.2f}{case.known_mean_temp_c:>12.2f}{error:>12.2f}"
        )

    mean_abs_error = total_abs_error / len(VALIDATION_CASES)
    print("-" * 72)
    print(f"Mean Absolute Error: {mean_abs_error:.2f} C across {len(VALIDATION_CASES)} cases "
          f"({len(VALIDATION_CASES)//2} cities x June & December)")
    print("\nCompare June-only vs December-only rows above: December running")
    print("consistently warmer than June relative to its own targets is a")
    print("known, still-unexplained seasonal bias (see docs/WHITEPAPER.md,")
    print("section 10) -- not a bug to 'fix' by adjusting a constant further.")


if __name__ == "__main__":
    run_validation()
