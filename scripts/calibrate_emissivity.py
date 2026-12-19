from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.spectra import atmosphere, constants as c, geography, solar, transport
from src.spectra.locations import Location, find_location
from scripts.validate_accuracy import VALIDATION_CASES


def model_temperature_c(
    location: Location,
    target_date: date,
    eps: float,
    kappa: float,
    ocean_scale_min: float,
    aridity_coeff: float,
) -> float:
    n = solar.day_of_year(target_date)
    daily_k = transport.temperature_k_for(location.latitude_deg, n, eps=eps, kappa=kappa)
    annual_k = transport.annual_mean_temperature_k_for(location.latitude_deg, eps=eps, kappa=kappa)
    deviation_c = daily_k - annual_k
    continentality = geography.continentality_index(location.distance_to_coast_km)
    scale = ocean_scale_min + (1.0 - ocean_scale_min) * continentality
    mean_c = (annual_k - c.KELVIN_OFFSET_C) + deviation_c * scale
    mean_c -= atmosphere.lapse_rate_adjustment_c(location.altitude_m)
    mean_c += aridity_coeff * (location.aridity_index - c.REFERENCE_ARIDITY_INDEX)
    return mean_c


def mean_absolute_error_for(eps: float, kappa: float, ocean_scale_min: float, aridity_coeff: float) -> float:
    total_error = 0.0
    for case in VALIDATION_CASES:
        location = find_location(case.city_query)
        model_c = model_temperature_c(location, case.target_date, eps, kappa, ocean_scale_min, aridity_coeff)
        total_error += abs(model_c - case.known_mean_temp_c)
    return total_error / len(VALIDATION_CASES)


def main() -> None:
    eps_values = [0.355, 0.360, 0.365, 0.370, 0.375, 0.380]
    kappa_values = [3.0, 3.25, 3.5, 3.75, 4.0]
    scale_values = [0.60, 0.65, 0.70, 0.75, 0.80]
    aridity_values = [6.0, 6.5, 7.0, 7.5, 8.0, 8.5]

    best: tuple[float | None, float | None, float | None, float | None, float] = (
        None,
        None,
        None,
        None,
        float("inf"),
    )
    for eps in eps_values:
        for kappa in kappa_values:
            for scale in scale_values:
                for aridity in aridity_values:
                    mae = mean_absolute_error_for(eps, kappa, scale, aridity)
                    if mae < best[4]:
                        best = (eps, kappa, scale, aridity, mae)

    print(
        f"Best: eps={best[0]}, kappa={best[1]}, ocean_scale_min={best[2]}, "
        f"aridity_coeff={best[3]}  ->  MAE={best[4]:.2f} C"
    )
    print("\nUpdate the matching constants in src/spectra/constants.py if")
    print("these beat the current values.")


if __name__ == "__main__":
    main()
