import math

from src.spectra.thermodynamics import diurnal_temperature_offset_c


def test_diurnal_offset_peaks_after_solar_noon():
    at_peak_hour = diurnal_temperature_offset_c(
        local_solar_hour=14.0, day_length_hours=12.0, continentality_index=0.5, aridity_index=0.5
    )
    at_noon = diurnal_temperature_offset_c(
        local_solar_hour=12.0, day_length_hours=12.0, continentality_index=0.5, aridity_index=0.5
    )
    assert at_peak_hour > at_noon


def test_diurnal_offset_amplitude_grows_with_continentality():
    coastal = diurnal_temperature_offset_c(
        local_solar_hour=14.0, day_length_hours=12.0, continentality_index=0.0, aridity_index=0.0
    )
    continental = diurnal_temperature_offset_c(
        local_solar_hour=14.0, day_length_hours=12.0, continentality_index=1.0, aridity_index=0.0
    )
    assert continental > coastal


def test_diurnal_offset_amplitude_grows_with_aridity():
    humid = diurnal_temperature_offset_c(
        local_solar_hour=14.0, day_length_hours=12.0, continentality_index=0.0, aridity_index=0.0
    )
    arid = diurnal_temperature_offset_c(
        local_solar_hour=14.0, day_length_hours=12.0, continentality_index=0.0, aridity_index=1.0
    )
    assert arid > humid


def test_coastal_desert_has_bigger_swing_than_coastal_humid_city():
    # The case that motivated adding aridity at all: Dubai (coastal, arid)
    # should swing much more than an equally coastal, humid city (Singapore).
    coastal_arid = diurnal_temperature_offset_c(
        local_solar_hour=14.0, day_length_hours=12.0, continentality_index=0.01, aridity_index=0.95
    )
    coastal_humid = diurnal_temperature_offset_c(
        local_solar_hour=14.0, day_length_hours=12.0, continentality_index=0.01, aridity_index=0.05
    )
    assert coastal_arid > coastal_humid


def test_diurnal_offset_is_near_zero_a_quarter_cycle_from_peak():
    offset = diurnal_temperature_offset_c(
        local_solar_hour=8.0, day_length_hours=12.0, continentality_index=0.5, aridity_index=0.5
    )
    assert math.isclose(offset, 0.0, abs_tol=0.1)
