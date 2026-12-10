from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date

from . import atmosphere, geography, solar, thermodynamics
from . import constants as c


@dataclass(frozen=True)
class TemperatureEstimate:
    estimated_temperature_c: float
    daily_mean_temperature_c: float
    solar_elevation_deg: float
    day_length_hours: float
    declination_deg: float
    transmittance: float
    albedo: float
    continentality_index: float
    altitude_adjustment_c: float


def _absorbed_irradiance_for_day(latitude_deg: float, day_of_year_n: int, albedo: float) -> float:
    declination = solar.solar_declination_deg(day_of_year_n)
    toa = solar.daily_mean_toa_irradiance_w_m2(latitude_deg, day_of_year_n)
    noon_elevation = solar.solar_elevation_deg(latitude_deg, declination, 0.0)
    transmittance = atmosphere.clear_sky_transmittance(noon_elevation)
    return toa * transmittance * (1.0 - albedo)


def lagged_absorbed_irradiance_w_m2(
    latitude_deg: float, day_of_year_n: int, albedo: float, lag_days: int = c.THERMAL_LAG_DAYS
) -> float:
    """Exponentially-weighted average of absorbed surface irradiance over the
    preceding `lag_days`, approximating thermal inertia: recent history
    matters, not just today's insolation.
    """
    window = lag_days * 3  # ~3 e-folding times captures over 95% of the weight
    weighted_sum = 0.0
    total_weight = 0.0
    for k in range(window):
        day = ((day_of_year_n - 1 - k) % 365) + 1
        absorbed = _absorbed_irradiance_for_day(latitude_deg, day, albedo)
        weight = math.exp(-k / lag_days)
        weighted_sum += weight * absorbed
        total_weight += weight
    return weighted_sum / total_weight


def annual_mean_absorbed_irradiance_w_m2(latitude_deg: float, albedo: float) -> float:
    """Absorbed irradiance averaged across all 365 days of the year — the
    baseline a real surface settles near thanks to heat storage and
    atmospheric/ocean heat transport. Neither mechanism is modelled
    explicitly; this average stands in for both as the reference point that
    seasonal swings perturb around (see estimate_temperature below).
    """
    total = sum(_absorbed_irradiance_for_day(latitude_deg, day, albedo) for day in range(1, 366))
    return total / 365.0


def estimate_temperature(
    latitude_deg: float,
    longitude_deg: float,
    target_date: date,
    utc_decimal_hour: float,
    altitude_m: float = 0.0,
    distance_to_coast_km: float = 500.0,
) -> TemperatureEstimate:
    """Estimate the climatological (typical, not real-time-actual) near-surface
    air temperature for a location, date, and clock time.

    Rather than solving a full radiative balance fresh from a single day's
    (lagged) absorbed irradiance — which has no heat-transport term and so
    produces unrealistic extremes under low insolation (deep high-latitude
    winter) — this computes an annual-mean radiative-equilibrium baseline for
    the latitude, then perturbs it using the Planck radiative-feedback
    linearization (dT = dF / (4*sigma*eps*T^3)): the standard way simple
    climate models convert a forcing anomaly into a temperature anomaly
    without the instability of a full quartic recompute.
    See docs/WHITEPAPER.md for full derivations and known limitations.
    """
    geography.validate_coordinates(latitude_deg, longitude_deg)

    n = solar.day_of_year(target_date)
    declination = solar.solar_declination_deg(n)
    day_len = solar.day_length_hours(latitude_deg, declination)

    local_solar_hour = solar.local_solar_time_hours(utc_decimal_hour, longitude_deg, n)
    hour_angle = solar.hour_angle_deg(local_solar_hour)
    elevation = solar.solar_elevation_deg(latitude_deg, declination, hour_angle)

    # Today's own noon elevation/transmittance — reported as a snapshot of
    # current conditions, independent of the annual-mean baseline below.
    noon_elevation = solar.solar_elevation_deg(latitude_deg, declination, 0.0)
    transmittance = atmosphere.clear_sky_transmittance(noon_elevation)

    albedo = geography.albedo_for_latitude(latitude_deg)
    lagged_absorbed = lagged_absorbed_irradiance_w_m2(latitude_deg, n, albedo)
    annual_mean_absorbed = annual_mean_absorbed_irradiance_w_m2(latitude_deg, albedo)

    t_annual_k = thermodynamics.radiative_equilibrium_temperature_k(annual_mean_absorbed)
    planck_feedback_w_m2_k = 4.0 * c.STEFAN_BOLTZMANN_W_M2_K4 * c.EFFECTIVE_EMISSIVITY * (t_annual_k ** 3)
    seasonal_perturbation_c = (lagged_absorbed - annual_mean_absorbed) / planck_feedback_w_m2_k

    mean_temp_c = (t_annual_k - c.KELVIN_OFFSET_C) + seasonal_perturbation_c

    altitude_drop_c = atmosphere.lapse_rate_adjustment_c(altitude_m)
    mean_temp_c -= altitude_drop_c

    continentality = geography.continentality_index(distance_to_coast_km)
    diurnal_offset = thermodynamics.diurnal_temperature_offset_c(
        local_solar_hour=local_solar_hour,
        day_length_hours=day_len,
        continentality_index=continentality,
    )

    return TemperatureEstimate(
        estimated_temperature_c=round(mean_temp_c + diurnal_offset, 2),
        daily_mean_temperature_c=round(mean_temp_c, 2),
        solar_elevation_deg=round(elevation, 2),
        day_length_hours=round(day_len, 2),
        declination_deg=round(declination, 2),
        transmittance=round(transmittance, 3),
        albedo=round(albedo, 3),
        continentality_index=round(continentality, 3),
        altitude_adjustment_c=round(altitude_drop_c, 2),
    )
