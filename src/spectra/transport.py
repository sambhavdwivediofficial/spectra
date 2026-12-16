from __future__ import annotations

import math
from functools import lru_cache

from . import atmosphere, constants as c, geography, solar


def _absorbed_for_day(latitude_deg: float, day_of_year_n: int, albedo: float) -> float:
    declination = solar.solar_declination_deg(day_of_year_n)
    toa = solar.daily_mean_toa_irradiance_w_m2(latitude_deg, day_of_year_n)
    noon_elevation = solar.solar_elevation_deg(latitude_deg, declination, 0.0)
    transmittance = atmosphere.clear_sky_transmittance(noon_elevation)
    return toa * transmittance * (1.0 - albedo)


def _band_centers() -> list[float]:
    """Latitude band centers, uniformly spaced in x = sin(latitude) so each
    band represents an equal area of the sphere (standard EBM discretization).
    """
    n = c.EBM_LATITUDE_BANDS
    x_edges = [-1.0 + 2.0 * i / n for i in range(n + 1)]
    x_centers = [(x_edges[i] + x_edges[i + 1]) / 2.0 for i in range(n)]
    return [math.degrees(math.asin(x)) for x in x_centers]


@lru_cache(maxsize=32)
def run_annual_cycle(
    eps: float = c.EFFECTIVE_EMISSIVITY, kappa: float = c.HEAT_TRANSPORT_KAPPA_W_M2_K
) -> tuple[tuple[float, ...], tuple[tuple[float, ...], ...]]:
    """Integrates the energy-balance model forward for several years and
    returns the final, stabilised annual cycle.

    Returns (band_latitudes, history) where history[day_of_year - 1][band_index]
    is that band's temperature in Kelvin on that day of the settled cycle.
    Cached per (eps, kappa) pair — the result depends on nothing else, so a
    given physics configuration only needs to be computed once per process.
    """
    latitudes = _band_centers()
    albedos = [geography.albedo_for_latitude(lat) for lat in latitudes]
    n_bands = len(latitudes)
    temperatures_k = [c.SEA_LEVEL_STANDARD_TEMPERATURE_K] * n_bands

    absorbed_by_day = [
        [_absorbed_for_day(latitudes[i], day, albedos[i]) for i in range(n_bands)] for day in range(1, 366)
    ]

    total_days = 365 * c.EBM_SPINUP_YEARS
    final_year: list[list[float]] = [[0.0] * n_bands for _ in range(365)]

    for day_index in range(total_days):
        day_of_year_n = (day_index % 365) + 1
        absorbed = absorbed_by_day[day_of_year_n - 1]
        emitted = [c.STEFAN_BOLTZMANN_W_M2_K4 * eps * (t ** 4) for t in temperatures_k]
        global_mean_k = sum(temperatures_k) / n_bands
        transport = [kappa * (global_mean_k - t) for t in temperatures_k]

        for i in range(n_bands):
            net_flux = absorbed[i] - emitted[i] + transport[i]
            temperatures_k[i] += (c.SECONDS_PER_DAY / c.EBM_HEAT_CAPACITY_J_M2_K) * net_flux

        if day_index >= total_days - 365:
            final_year[day_of_year_n - 1] = list(temperatures_k)

    return tuple(latitudes), tuple(tuple(day) for day in final_year)


def _interpolate(band_latitudes: tuple[float, ...], values: tuple[float, ...], latitude_deg: float) -> float:
    x_centers = [math.sin(math.radians(lat)) for lat in band_latitudes]
    x = math.sin(math.radians(latitude_deg))
    if x <= x_centers[0]:
        return values[0]
    if x >= x_centers[-1]:
        return values[-1]
    for i in range(len(x_centers) - 1):
        if x_centers[i] <= x <= x_centers[i + 1]:
            frac = (x - x_centers[i]) / (x_centers[i + 1] - x_centers[i])
            return values[i] + frac * (values[i + 1] - values[i])
    raise AssertionError("unreachable: x_centers is monotonic and the two clamps above cover its full range")


def temperature_k_for(
    latitude_deg: float,
    day_of_year_n: int,
    eps: float = c.EFFECTIVE_EMISSIVITY,
    kappa: float = c.HEAT_TRANSPORT_KAPPA_W_M2_K,
) -> float:
    """Interpolates the settled annual cycle to an arbitrary latitude and
    day of year, in x = sin(latitude) space to match the model's own
    discretization.
    """
    band_latitudes, history = run_annual_cycle(eps, kappa)
    return _interpolate(band_latitudes, history[day_of_year_n - 1], latitude_deg)


def annual_mean_temperature_k_for(
    latitude_deg: float, eps: float = c.EFFECTIVE_EMISSIVITY, kappa: float = c.HEAT_TRANSPORT_KAPPA_W_M2_K
) -> float:
    """The settled cycle's own 365-day average at an arbitrary latitude —
    the baseline that a location's seasonal swing is a deviation from (see
    estimator.py's continentality-scaled seasonal damping).
    """
    band_latitudes, history = run_annual_cycle(eps, kappa)
    n_bands = len(band_latitudes)
    band_annual_means = tuple(
        sum(history[day][band] for day in range(365)) / 365.0 for band in range(n_bands)
    )
    return _interpolate(band_latitudes, band_annual_means, latitude_deg)
