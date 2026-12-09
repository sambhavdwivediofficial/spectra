"""Solar position and radiation geometry.

Day-of-year based formulas (Spencer, 1971 and Cooper, 1969) are standard
approximations used across solar engineering and agrometeorology literature.
All public angle arguments/returns are in degrees.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date

from . import constants as c


def day_of_year(d: date) -> int:
    return d.timetuple().tm_yday


def _fourier_day_angle_rad(n: int) -> float:
    """Day angle B (radians) used by Spencer's Fourier series."""
    return 2.0 * math.pi * (n - 1) / 365.0


def solar_declination_deg(n: int) -> float:
    """Solar declination (Cooper, 1969 approximation)."""
    return c.EARTH_AXIAL_TILT_DEG * math.sin(math.radians(360.0 / 365.0 * (284 + n)))


def earth_orbit_eccentricity_factor(n: int) -> float:
    """Inverse-square eccentricity correction of Earth-Sun distance (Spencer, 1971)."""
    b = _fourier_day_angle_rad(n)
    return (
        1.00011
        + 0.034221 * math.cos(b)
        + 0.00128 * math.sin(b)
        + 0.000719 * math.cos(2 * b)
        + 0.000077 * math.sin(2 * b)
    )


def equation_of_time_minutes(n: int) -> float:
    """Equation of time (Spencer, 1971), in minutes, for true-solar-time correction."""
    b = _fourier_day_angle_rad(n)
    return 229.18 * (
        0.000075
        + 0.001868 * math.cos(b)
        - 0.032077 * math.sin(b)
        - 0.014615 * math.cos(2 * b)
        - 0.040849 * math.sin(2 * b)
    )


def local_solar_time_hours(utc_decimal_hour: float, longitude_deg: float, n: int) -> float:
    """Apparent solar time from UTC clock time, longitude, and equation of time."""
    eot = equation_of_time_minutes(n)
    correction_minutes = 4.0 * longitude_deg + eot  # 4 minutes of time per degree of longitude
    return (utc_decimal_hour + correction_minutes / 60.0) % 24.0


def hour_angle_deg(solar_time_hours: float) -> float:
    return 15.0 * (solar_time_hours - 12.0)


def solar_elevation_deg(latitude_deg: float, declination_deg: float, hour_angle_deg_: float) -> float:
    phi = math.radians(latitude_deg)
    delta = math.radians(declination_deg)
    h = math.radians(hour_angle_deg_)
    sin_alpha = math.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta) * math.cos(h)
    return math.degrees(math.asin(max(-1.0, min(1.0, sin_alpha))))


def sunset_hour_angle_deg(latitude_deg: float, declination_deg: float) -> float:
    """Clipped to handle polar day/night, where tan(phi)*tan(delta) exceeds 1."""
    phi = math.radians(latitude_deg)
    delta = math.radians(declination_deg)
    cos_h0 = -math.tan(phi) * math.tan(delta)
    return math.degrees(math.acos(max(-1.0, min(1.0, cos_h0))))


def day_length_hours(latitude_deg: float, declination_deg: float) -> float:
    return (2.0 / 15.0) * sunset_hour_angle_deg(latitude_deg, declination_deg)


def daily_mean_toa_irradiance_w_m2(latitude_deg: float, n: int) -> float:
    """24-hour mean top-of-atmosphere irradiance for a given latitude and day of year.

    Implements the extraterrestrial radiation formula from FAO-56 Penman-Monteith
    (Allen et al., 1998, Eq. 21), expressed directly in W/m^2 so no further
    division by a sphere-to-disk geometry factor is required downstream.
    """
    declination = solar_declination_deg(n)
    delta = math.radians(declination)
    phi = math.radians(latitude_deg)
    dr = earth_orbit_eccentricity_factor(n)
    h0 = math.radians(sunset_hour_angle_deg(latitude_deg, declination))

    return (c.SOLAR_CONSTANT_W_M2 * dr / math.pi) * (
        h0 * math.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta) * math.sin(h0)
    )


@dataclass(frozen=True)
class SolarGeometry:
    day_of_year: int
    declination_deg: float
    eccentricity_factor: float
    sunset_hour_angle_deg: float
    day_length_hours: float
    daily_mean_toa_irradiance_w_m2: float


def compute_solar_geometry(latitude_deg: float, d: date) -> SolarGeometry:
    n = day_of_year(d)
    declination = solar_declination_deg(n)
    return SolarGeometry(
        day_of_year=n,
        declination_deg=declination,
        eccentricity_factor=earth_orbit_eccentricity_factor(n),
        sunset_hour_angle_deg=sunset_hour_angle_deg(latitude_deg, declination),
        day_length_hours=day_length_hours(latitude_deg, declination),
        daily_mean_toa_irradiance_w_m2=daily_mean_toa_irradiance_w_m2(latitude_deg, n),
    )
