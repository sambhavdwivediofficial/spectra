import math

from src.spectra.thermodynamics import diurnal_temperature_offset_c


def test_diurnal_offset_peaks_after_solar_noon():
    at_peak_hour = diurnal_temperature_offset_c(
        local_solar_hour=14.0, day_length_hours=12.0, continentality_index=0.5
    )
    at_noon = diurnal_temperature_offset_c(
        local_solar_hour=12.0, day_length_hours=12.0, continentality_index=0.5
    )
    assert at_peak_hour > at_noon


def test_diurnal_offset_amplitude_grows_with_continentality():
    coastal = diurnal_temperature_offset_c(
        local_solar_hour=14.0, day_length_hours=12.0, continentality_index=0.0
    )
    continental = diurnal_temperature_offset_c(
        local_solar_hour=14.0, day_length_hours=12.0, continentality_index=1.0
    )
    assert continental > coastal


def test_diurnal_offset_is_near_zero_a_quarter_cycle_from_peak():
    # Peak is at 14:00 solar time; 6 hours either side is the cosine
    # cycle's zero-crossing.
    offset = diurnal_temperature_offset_c(
        local_solar_hour=8.0, day_length_hours=12.0, continentality_index=0.5
    )
    assert math.isclose(offset, 0.0, abs_tol=0.1)
