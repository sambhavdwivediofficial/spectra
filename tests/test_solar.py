"""Unit tests for solar position formulas against known reference values."""

import math

from src.spectra import solar


def test_declination_at_summer_solstice():
    declination = solar.solar_declination_deg(172)  # ~21 June
    assert math.isclose(declination, 23.44, abs_tol=0.5)


def test_declination_at_equinox_is_near_zero():
    declination = solar.solar_declination_deg(80)  # ~21 March
    assert abs(declination) < 2.0


def test_day_length_is_twelve_hours_at_equator():
    declination = solar.solar_declination_deg(80)
    length = solar.day_length_hours(0.0, declination)
    assert math.isclose(length, 12.0, abs_tol=0.2)


def test_polar_day_length_handles_extremes():
    declination = solar.solar_declination_deg(172)
    length = solar.day_length_hours(75.0, declination)
    assert length > 20.0


def test_solar_elevation_is_maximum_near_solar_noon():
    declination = solar.solar_declination_deg(172)
    noon_elevation = solar.solar_elevation_deg(28.6, declination, 0.0)
    morning_elevation = solar.solar_elevation_deg(28.6, declination, -60.0)
    assert noon_elevation > morning_elevation
