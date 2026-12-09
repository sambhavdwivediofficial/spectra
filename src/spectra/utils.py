"""Small shared helpers: parsing and unit conversion."""

from __future__ import annotations

from datetime import date, datetime


def parse_date(date_str: str) -> date:
    return datetime.strptime(date_str, "%Y-%m-%d").date()


def parse_clock_time_to_decimal_hour(time_str: str) -> float:
    """Parse an HH:MM 24-hour UTC clock time into a decimal hour, e.g. '14:30' -> 14.5."""
    hours_str, minutes_str = time_str.split(":")
    hours, minutes = int(hours_str), int(minutes_str)
    if not (0 <= hours < 24 and 0 <= minutes < 60):
        raise ValueError(f"Invalid time: {time_str}")
    return hours + minutes / 60.0


def celsius_to_fahrenheit(temp_c: float) -> float:
    return temp_c * 9.0 / 5.0 + 32.0
