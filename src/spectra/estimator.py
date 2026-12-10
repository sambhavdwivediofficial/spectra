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


def lagged_absorbed_irradiance_w_m2(
    latitude_deg: float, day_of_year_n: int, albedo: float, lag_days: int = c.THERMAL_LAG_DAYS
) -> float:
    """Exponentially-weighted average of absorbed surface irradiance over the
    preceding `lag_days`, approximating the surface-atmosphere system's
    thermal inertia: real surface temperature responds to an accumulated
    recent history of solar heating, not to a single day's insolation. This
    is why real seasonal extremes lag weeks behind the solstices rather than
    coinciding with them, and why a pure single-day radiative balance
    produces unrealistic extremes in low-insolation winter conditions
    (see docs/WHITEPAPER.md, section 10).

    Each lagged day's own solar elevation and transmittance are used (not
    today's), since both genuinely differed on that day; only albedo is held
    at today's latitude-based value, since it does not vary day to day.
    """
    total_weight = 0.0
    weighted_sum = 0.0
    window = lag_days * 3  # ~3 e-folding times captures over 95% of the weight
    for k in range(window):
        day = ((day_of_year_n - 1 - k) % 365) + 1
        declination = solar.solar_declination_deg(day)
        toa = solar.daily_mean_toa_irradiance_w_m2(latitude_deg, day)
        noon_elevation = solar.solar_elevation_deg(latitude_deg, declination, 0.0)
        transmittance = atmosphere.clear_sky_transmittance(noon_elevation)
        absorbed = toa * transmittance * (1.0 - albedo)

        weight = math.exp(-k / lag_days)
        weighted_sum += weight * absorbed
        total_weight += weight

    return weighted_sum / total_weight


def estimate_temperature(
    latitude_deg: float,
    longitude_deg: float,
    target_date: date,
    utc_decimal_hour: float,
    altitude_m: float = 0.0,
    distance_to_coast_km: float = 500.0,
) -> TemperatureEstimate:
    """Estimate the climatological (typical, not real-time-actual) near-surface
    air temperature for a location, date, and clock time, from orbital mechanics,
    clear-sky radiative transfer, atmospheric thermodynamics, and a simplified
    thermal-inertia lag alone. See docs/WHITEPAPER.md for full derivations and
    known limitations.
    """
    geography.validate_coordinates(latitude_deg, longitude_deg)

    n = solar.day_of_year(target_date)
    declination = solar.solar_declination_deg(n)
    day_len = solar.day_length_hours(latitude_deg, declination)

    local_solar_hour = solar.local_solar_time_hours(utc_decimal_hour, longitude_deg, n)
    hour_angle = solar.hour_angle_deg(local_solar_hour)
    elevation = solar.solar_elevation_deg(latitude_deg, declination, hour_angle)

    # Today's own noon elevation/transmittance — shown to the user as a
    # snapshot of current conditions, independent of the lag model below.
    noon_elevation = solar.solar_elevation_deg(latitude_deg, declination, 0.0)
    transmittance = atmosphere.clear_sky_transmittance(noon_elevation)

    albedo = geography.albedo_for_latitude(latitude_deg)
    absorbed = lagged_absorbed_irradiance_w_m2(latitude_deg, n, albedo)
    mean_temp_c = thermodynamics.radiative_equilibrium_temperature_k(absorbed) - c.KELVIN_OFFSET_C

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
