from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from . import atmosphere, geography, solar, thermodynamics, transport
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

    The daily-mean baseline comes from a latitudinal energy-balance model
    (transport.py) that includes a simplified heat-transport term — without
    it, a purely local radiative balance is drastically wrong at mid-to-high
    latitudes (see docs/WHITEPAPER.md, section 10). Altitude, and a diurnal
    day/night cycle scaled by continentality, are applied on top.
    """
    geography.validate_coordinates(latitude_deg, longitude_deg)

    n = solar.day_of_year(target_date)
    declination = solar.solar_declination_deg(n)
    day_len = solar.day_length_hours(latitude_deg, declination)

    local_solar_hour = solar.local_solar_time_hours(utc_decimal_hour, longitude_deg, n)
    hour_angle = solar.hour_angle_deg(local_solar_hour)
    elevation = solar.solar_elevation_deg(latitude_deg, declination, hour_angle)

    # Reported as a snapshot of today's clear-sky conditions; independent of
    # the energy-balance model's own baseline below.
    noon_elevation = solar.solar_elevation_deg(latitude_deg, declination, 0.0)
    transmittance = atmosphere.clear_sky_transmittance(noon_elevation)
    albedo = geography.albedo_for_latitude(latitude_deg)

    mean_temp_k = transport.temperature_k_for(latitude_deg, n)
    mean_temp_c = mean_temp_k - c.KELVIN_OFFSET_C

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
