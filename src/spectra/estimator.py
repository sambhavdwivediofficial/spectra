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
    aridity_adjustment_c: float


def estimate_temperature(
    latitude_deg: float,
    longitude_deg: float,
    target_date: date,
    utc_decimal_hour: float,
    altitude_m: float = 0.0,
    distance_to_coast_km: float = 500.0,
    aridity_index: float = c.REFERENCE_ARIDITY_INDEX,
) -> TemperatureEstimate:
    """Estimate the climatological (typical, not real-time-actual) near-surface
    air temperature for a location, date, and clock time.

    The baseline comes from a latitudinal energy-balance model (transport.py)
    with heat transport; that latitude's seasonal deviation from its own
    annual mean is scaled by how coastal the location is (geography.py); a
    static aridity_index then nudges the result warmer (dry, little
    evapotranspiration) or cooler (humid) relative to the validation set's
    own average aridity. Altitude and a diurnal cycle are applied on top.
    See docs/WHITEPAPER.md for full derivations and known limitations.
    """
    geography.validate_coordinates(latitude_deg, longitude_deg)
    geography.validate_aridity_index(aridity_index)
    geography.validate_altitude_m(altitude_m)

    n = solar.day_of_year(target_date)
    declination = solar.solar_declination_deg(n)
    day_len = solar.day_length_hours(latitude_deg, declination)

    local_solar_hour = solar.local_solar_time_hours(utc_decimal_hour, longitude_deg, n)
    hour_angle = solar.hour_angle_deg(local_solar_hour)
    elevation = solar.solar_elevation_deg(latitude_deg, declination, hour_angle)

    noon_elevation = solar.solar_elevation_deg(latitude_deg, declination, 0.0)
    transmittance = atmosphere.clear_sky_transmittance(noon_elevation)
    albedo = geography.albedo_for_latitude(latitude_deg)
    continentality = geography.continentality_index(distance_to_coast_km)

    daily_value_k = transport.temperature_k_for(latitude_deg, n)
    annual_mean_k = transport.annual_mean_temperature_k_for(latitude_deg)
    seasonal_deviation_c = daily_value_k - annual_mean_k
    seasonal_scale = c.SEASONAL_OCEAN_SCALE_MIN + (1.0 - c.SEASONAL_OCEAN_SCALE_MIN) * continentality
    mean_temp_c = (annual_mean_k - c.KELVIN_OFFSET_C) + seasonal_deviation_c * seasonal_scale

    altitude_adjustment_c = -atmosphere.lapse_rate_adjustment_c(altitude_m)
    mean_temp_c += altitude_adjustment_c

    aridity_adjustment_c = c.ARIDITY_WARMING_COEFFICIENT_C * (aridity_index - c.REFERENCE_ARIDITY_INDEX)
    mean_temp_c += aridity_adjustment_c

    diurnal_offset = thermodynamics.diurnal_temperature_offset_c(
        local_solar_hour=local_solar_hour,
        day_length_hours=day_len,
        continentality_index=continentality,
        aridity_index=aridity_index,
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
        altitude_adjustment_c=round(altitude_adjustment_c, 2),
        aridity_adjustment_c=round(aridity_adjustment_c, 2),
    )
