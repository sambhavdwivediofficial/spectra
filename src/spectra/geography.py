from __future__ import annotations

import math
from enum import Enum


def validate_coordinates(latitude_deg: float, longitude_deg: float) -> None:
    if not -90.0 <= latitude_deg <= 90.0:
        raise ValueError(f"Latitude out of range [-90, 90]: {latitude_deg}")
    if not -180.0 <= longitude_deg <= 180.0:
        raise ValueError(f"Longitude out of range [-180, 180]: {longitude_deg}")


def validate_aridity_index(aridity_index: float) -> None:
    if not 0.0 <= aridity_index <= 1.0:
        raise ValueError(f"aridity_index out of range [0, 1] (0=humid, 1=arid desert): {aridity_index}")


def validate_altitude_m(altitude_m: float) -> None:
    """Earth's actual elevation range, with a little margin: the Dead Sea
    shore is about -430 m, Everest's summit about 8849 m."""
    if not -500.0 <= altitude_m <= 9000.0:
        raise ValueError(f"altitude_m out of Earth's plausible range [-500, 9000]: {altitude_m}")


def continentality_index(distance_to_coast_km: float) -> float:
    """Saturating 0-1 index: 0 near the coast (damped swings), 1 deep inland (amplified swings).

    The 500 km decay scale is an empirical approximation, not a measured constant.
    """
    distance_to_coast_km = max(distance_to_coast_km, 0.0)
    return 1.0 - math.exp(-distance_to_coast_km / 500.0)


def albedo_for_latitude(latitude_deg: float) -> float:
    """Surface albedo as a smooth function of absolute latitude.

    Low near the equator (ocean/vegetation dominated), rising toward the poles
    (snow/ice dominated) — a simplified ice-albedo feedback parameterization,
    not real land-cover or satellite reflectance data.
    """
    from . import constants as c

    abs_lat = abs(latitude_deg)
    transition = 1.0 / (
        1.0 + math.exp(-(abs_lat - c.ALBEDO_TRANSITION_LATITUDE_DEG) / c.ALBEDO_TRANSITION_WIDTH_DEG)
    )
    return c.ICE_FREE_ALBEDO + (c.ICE_COVERED_ALBEDO - c.ICE_FREE_ALBEDO) * transition


class LatitudeBand(Enum):
    TROPICAL = "tropical"
    SUBTROPICAL = "subtropical"
    TEMPERATE = "temperate"
    POLAR = "polar"


def classify_latitude_band(latitude_deg: float) -> LatitudeBand:
    """Reserved for future per-zone calibration of seasonal/diurnal amplitude."""
    abs_lat = abs(latitude_deg)
    if abs_lat < 23.44:
        return LatitudeBand.TROPICAL
    if abs_lat < 35.0:
        return LatitudeBand.SUBTROPICAL
    if abs_lat < 66.56:
        return LatitudeBand.TEMPERATE
    return LatitudeBand.POLAR
