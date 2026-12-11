from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.spectra import solar, transport
from src.spectra.locations import find_location
from scripts.validate_accuracy import VALIDATION_CASES


def mean_absolute_error_for(eps: float, kappa: float) -> float:
    total_error = 0.0
    for case in VALIDATION_CASES:
        location = find_location(case.city_query)
        n = solar.day_of_year(case.target_date)
        model_c = transport.temperature_k_for(location.latitude_deg, n, eps=eps, kappa=kappa) - 273.15
        total_error += abs(model_c - case.known_mean_temp_c)
    return total_error / len(VALIDATION_CASES)


def main() -> None:
    eps_values = [0.34, 0.35, 0.36, 0.37, 0.38, 0.39, 0.40]
    kappa_values = [2.5, 3.0, 3.5, 4.0, 4.5, 5.0]

    print(f"{'eps':>6}{'kappa':>8}{'MAE (C)':>10}")
    print("-" * 24)

    best = (None, None, float("inf"))
    for eps in eps_values:
        for kappa in kappa_values:
            mae = mean_absolute_error_for(eps, kappa)
            print(f"{eps:>6.2f}{kappa:>8.1f}{mae:>10.2f}")
            if mae < best[2]:
                best = (eps, kappa, mae)

    print("-" * 24)
    print(f"Best: eps={best[0]}, kappa={best[1]}  ->  MAE={best[2]:.2f} C")
    print("\nUpdate EFFECTIVE_EMISSIVITY and HEAT_TRANSPORT_KAPPA_W_M2_K in")
    print("src/spectra/constants.py to these values if they beat the current ones.")


if __name__ == "__main__":
    main()
