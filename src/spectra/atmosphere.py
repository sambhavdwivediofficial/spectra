"""Standard-atmosphere thermodynamics and clear-sky radiative transmittance."""

from __future__ import annotations

import math

from . import constants as c


def pressure_at_altitude_hpa(
    altitude_m: float, sea_level_temperature_k: float = c.SEA_LEVEL_STANDARD_TEMPERATURE_K
) -> float:
    """Barometric pressure via the ISA troposphere model (valid below ~11 km)."""
    lapse_rate_k_per_m = c.STANDARD_LAPSE_RATE_K_PER_KM / 1000.0
    exponent = c.GRAVITATIONAL_ACCELERATION_M_S2 / (c.GAS_CONSTANT_DRY_AIR_J_PER_KG_K * lapse_rate_k_per_m)
    temperature_ratio = max(1.0 - (lapse_rate_k_per_m * altitude_m) / sea_level_temperature_k, 1e-6)
    return c.SEA_LEVEL_STANDARD_PRESSURE_HPA * (temperature_ratio ** exponent)


def lapse_rate_adjustment_c(altitude_m: float) -> float:
    """Temperature drop (positive value, Celsius degrees) from altitude under the standard lapse rate."""
    return c.STANDARD_LAPSE_RATE_K_PER_KM * (altitude_m / 1000.0)


def air_density_kg_m3(pressure_hpa: float, temperature_k: float) -> float:
    """Ideal gas law for dry air: rho = P / (R_specific * T)."""
    return (pressure_hpa * 100.0) / (c.GAS_CONSTANT_DRY_AIR_J_PER_KG_K * temperature_k)


def kasten_young_air_mass(elevation_deg: float) -> float:
    """Optical air mass (Kasten & Young, 1989); diverges below the horizon so elevation is clipped."""
    elevation_deg = max(elevation_deg, 0.0001)
    return 1.0 / (math.sin(math.radians(elevation_deg)) + 0.50572 * (elevation_deg + 6.07995) ** -1.6364)


def clear_sky_transmittance(elevation_deg: float) -> float:
    """Broadband clear-sky transmittance (Meinel & Meinel, 1976: 0.7^(AM^0.678))."""
    if elevation_deg <= 0:
        return 0.0
    return 0.7 ** (kasten_young_air_mass(elevation_deg) ** 0.678)
