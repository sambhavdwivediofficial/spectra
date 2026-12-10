from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.spectra import atmosphere, constants as c, solar
from src.spectra.estimator import lagged_absorbed_irradiance_w_m2
from src.spectra.geography import albedo_for_latitude
from src.spectra.locations import find_location
from scripts.validate_accuracy import VALIDATION_CASES


def required_emissivity_for_case(case) -> float:
    location = find_location(case.city_query)
    n = solar.day_of_year(case.target_date)
    albedo = albedo_for_latitude(location.latitude_deg)
    absorbed = lagged_absorbed_irradiance_w_m2(location.latitude_deg, n, albedo)

    altitude_drop_c = atmosphere.lapse_rate_adjustment_c(location.altitude_m)
    required_t_rad_eq_k = case.known_mean_temp_c + altitude_drop_c + c.KELVIN_OFFSET_C

    return absorbed / (c.STEFAN_BOLTZMANN_W_M2_K4 * required_t_rad_eq_k ** 4)


def main() -> None:
    print(f"{'Location':<24}{'Required emissivity':>22}")
    print("-" * 46)

    required_values = []
    for case in VALIDATION_CASES:
        eps_required = required_emissivity_for_case(case)
        required_values.append(eps_required)
        location = find_location(case.city_query)
        print(f"{location.name + ', ' + location.country:<24}{eps_required:>22.4f}")

    mean_eps = sum(required_values) / len(required_values)
    spread = max(required_values) - min(required_values)
    print("-" * 46)
    print(f"Mean required emissivity : {mean_eps:.4f}  (current constant: {c.EFFECTIVE_EMISSIVITY})")
    print(f"Spread across cities      : {spread:.4f}")
    print("\nA non-zero spread means a single global constant cannot fit every")
    print("city exactly — the remaining gap is humidity/greenhouse variation")
    print("beyond the generic thermal lag this model now applies.")


if __name__ == "__main__":
    main()
