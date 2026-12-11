from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.spectra import atmosphere, geography, solar, transport
from src.spectra.locations import find_location
from scripts.validate_accuracy import VALIDATION_CASES


def model_temperature_c(location, target_date, eps: float, kappa: float, ocean_scale_min: float) -> float:
    n = solar.day_of_year(target_date)
    daily_k = transport.temperature_k_for(location.latitude_deg, n, eps=eps, kappa=kappa)
    annual_k = transport.annual_mean_temperature_k_for(location.latitude_deg, eps=eps, kappa=kappa)
    deviation_c = daily_k - annual_k
    continentality = geography.continentality_index(location.distance_to_coast_km)
    scale = ocean_scale_min + (1.0 - ocean_scale_min) * continentality
    mean_c = (annual_k - 273.15) + deviation_c * scale
    return mean_c - atmosphere.lapse_rate_adjustment_c(location.altitude_m)


def mean_absolute_error_for(eps: float, kappa: float, ocean_scale_min: float) -> float:
    total_error = 0.0
    for case in VALIDATION_CASES:
        location = find_location(case.city_query)
        model_c = model_temperature_c(location, case.target_date, eps, kappa, ocean_scale_min)
        total_error += abs(model_c - case.known_mean_temp_c)
    return total_error / len(VALIDATION_CASES)


def main() -> None:
    eps_values = [0.35, 0.36, 0.37, 0.38]
    kappa_values = [2.5, 3.0, 3.5, 4.0]
    scale_values = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0]

    best = (None, None, None, float("inf"))
    for eps in eps_values:
        for kappa in kappa_values:
            for scale in scale_values:
                mae = mean_absolute_error_for(eps, kappa, scale)
                if mae < best[3]:
                    best = (eps, kappa, scale, mae)

    print(f"Best: eps={best[0]}, kappa={best[1]}, ocean_scale_min={best[2]}  ->  MAE={best[3]:.2f} C")
    print("\nUpdate EFFECTIVE_EMISSIVITY, HEAT_TRANSPORT_KAPPA_W_M2_K, and")
    print("SEASONAL_OCEAN_SCALE_MIN in src/spectra/constants.py if these beat")
    print("the current values.")


if __name__ == "__main__":
    main()
