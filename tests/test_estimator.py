"""Integration tests for the end-to-end estimation pipeline."""

from datetime import date

import pytest

from src.spectra.estimator import estimate_temperature


def test_equatorial_noon_is_warmer_than_polar_noon_same_day():
    target_date = date(2026, 6, 21)
    equatorial = estimate_temperature(0.0, 0.0, target_date, utc_decimal_hour=12.0)
    polar = estimate_temperature(70.0, 0.0, target_date, utc_decimal_hour=12.0)
    assert equatorial.estimated_temperature_c > polar.estimated_temperature_c


def test_altitude_cools_the_estimate():
    target_date = date(2026, 6, 21)
    sea_level = estimate_temperature(28.6, 77.2, target_date, utc_decimal_hour=12.0, altitude_m=0.0)
    mountain = estimate_temperature(28.6, 77.2, target_date, utc_decimal_hour=12.0, altitude_m=3000.0)
    assert mountain.estimated_temperature_c < sea_level.estimated_temperature_c


def test_invalid_latitude_raises():
    with pytest.raises(ValueError):
        estimate_temperature(95.0, 0.0, date(2026, 1, 1), utc_decimal_hour=12.0)
