"""Unit tests for atmospheric thermodynamics formulas."""

import math

from src.spectra import atmosphere


def test_pressure_decreases_with_altitude():
    assert atmosphere.pressure_at_altitude_hpa(0.0) > atmosphere.pressure_at_altitude_hpa(5000.0)


def test_pressure_at_sea_level_matches_standard():
    assert math.isclose(atmosphere.pressure_at_altitude_hpa(0.0), 1013.25, abs_tol=0.5)


def test_lapse_rate_adjustment_scales_with_altitude():
    assert math.isclose(atmosphere.lapse_rate_adjustment_c(1000.0), 6.5, abs_tol=0.01)
    assert atmosphere.lapse_rate_adjustment_c(2000.0) > atmosphere.lapse_rate_adjustment_c(1000.0)


def test_transmittance_zero_below_horizon():
    assert atmosphere.clear_sky_transmittance(-5.0) == 0.0


def test_transmittance_higher_at_zenith_than_near_horizon():
    assert atmosphere.clear_sky_transmittance(85.0) > atmosphere.clear_sky_transmittance(5.0)
