import pytest

from src.spectra.geography import (
    LatitudeBand,
    albedo_for_latitude,
    classify_latitude_band,
    continentality_index,
    validate_coordinates,
)


def test_validate_coordinates_accepts_valid_pair():
    validate_coordinates(28.6139, 77.2090)  # should not raise


def test_validate_coordinates_rejects_latitude_out_of_range():
    with pytest.raises(ValueError):
        validate_coordinates(95.0, 0.0)


def test_validate_coordinates_rejects_longitude_out_of_range():
    with pytest.raises(ValueError):
        validate_coordinates(0.0, 200.0)


def test_continentality_index_zero_at_the_coast():
    assert continentality_index(0.0) == 0.0


def test_continentality_index_increases_with_distance():
    assert continentality_index(1000.0) > continentality_index(100.0)


def test_continentality_index_negative_distance_clamped_to_zero():
    assert continentality_index(-50.0) == continentality_index(0.0)


def test_albedo_symmetric_in_latitude_sign():
    assert albedo_for_latitude(45.0) == albedo_for_latitude(-45.0)


def test_albedo_higher_near_poles_than_equator():
    assert albedo_for_latitude(85.0) > albedo_for_latitude(0.0)


def test_classify_latitude_band_tropical():
    assert classify_latitude_band(10.0) == LatitudeBand.TROPICAL


def test_classify_latitude_band_subtropical():
    assert classify_latitude_band(28.0) == LatitudeBand.SUBTROPICAL


def test_classify_latitude_band_temperate():
    assert classify_latitude_band(50.0) == LatitudeBand.TEMPERATE


def test_classify_latitude_band_polar():
    assert classify_latitude_band(70.0) == LatitudeBand.POLAR


def test_classify_latitude_band_symmetric_in_sign():
    assert classify_latitude_band(50.0) == classify_latitude_band(-50.0)
