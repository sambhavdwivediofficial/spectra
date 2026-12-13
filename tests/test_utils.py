import pytest

from src.spectra.utils import celsius_to_fahrenheit, parse_clock_time_to_decimal_hour, parse_date


def test_parse_date_valid():
    d = parse_date("2026-06-15")
    assert d.year == 2026 and d.month == 6 and d.day == 15


def test_parse_date_invalid_format_raises():
    with pytest.raises(ValueError):
        parse_date("15-06-2026")


def test_parse_clock_time_to_decimal_hour_on_the_hour():
    assert parse_clock_time_to_decimal_hour("14:00") == 14.0


def test_parse_clock_time_to_decimal_hour_half_hour():
    assert parse_clock_time_to_decimal_hour("14:30") == 14.5


def test_parse_clock_time_to_decimal_hour_invalid_hour_raises():
    with pytest.raises(ValueError):
        parse_clock_time_to_decimal_hour("24:00")


def test_parse_clock_time_to_decimal_hour_invalid_minute_raises():
    with pytest.raises(ValueError):
        parse_clock_time_to_decimal_hour("10:60")


def test_celsius_to_fahrenheit_freezing_point():
    assert celsius_to_fahrenheit(0.0) == 32.0


def test_celsius_to_fahrenheit_boiling_point():
    assert celsius_to_fahrenheit(100.0) == 212.0
