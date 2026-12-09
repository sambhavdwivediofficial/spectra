"""Surface energy balance and empirical diurnal temperature modelling."""

from __future__ import annotations

import math

from . import constants as c


def absorbed_surface_irradiance_w_m2(
    toa_irradiance_w_m2: float, transmittance: float, albedo: float = c.EARTH_MEAN_ALBEDO
) -> float:
    return toa_irradiance_w_m2 * transmittance * (1.0 - albedo)


def radiative_equilibrium_temperature_k(
    absorbed_irradiance_w_m2: float, effective_emissivity: float = c.EFFECTIVE_EMISSIVITY
) -> float:
    """Temperature at which emitted longwave balances absorbed shortwave radiation.

    No extra /4 geometric factor is applied: the input irradiance is already a
    24-hour, latitude-specific average (see solar.daily_mean_toa_irradiance_w_m2),
    not the whole-planet solar constant used in global energy-balance models.
    """
    absorbed_irradiance_w_m2 = max(absorbed_irradiance_w_m2, 1e-6)
    return (absorbed_irradiance_w_m2 / (c.STEFAN_BOLTZMANN_W_M2_K4 * effective_emissivity)) ** 0.25


def diurnal_temperature_offset_c(
    local_solar_hour: float,
    day_length_hours: float,
    continentality_index: float,
    base_amplitude_c: float = 6.0,
    peak_hour_offset: float = 2.0,
) -> float:
    """Single-sinusoid daily temperature cycle about the daily mean (cf. Parton & Logan, 1981).

    Peaks `peak_hour_offset` hours after solar noon (thermal lag of sensible
    heating behind peak insolation); amplitude scales with continentality and
    day length.
    """
    peak_hour = 12.0 + peak_hour_offset
    day_length_scale = min(day_length_hours / 12.0, 1.5)
    amplitude = base_amplitude_c * (0.4 + 0.6 * continentality_index) * day_length_scale
    phase = 2.0 * math.pi * (local_solar_hour - peak_hour) / 24.0
    return amplitude * math.cos(phase)
