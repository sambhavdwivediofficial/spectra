"""SPECTRA command-line interface.

Example:
    python cli.py --lat 28.6139 --lon 77.2090 --date 2026-06-15 --time 12:00 --altitude 216
"""

from __future__ import annotations

import argparse

from src.spectra.estimator import estimate_temperature
from src.spectra.utils import celsius_to_fahrenheit, parse_clock_time_to_decimal_hour, parse_date


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="SPECTRA: physics-based climatological temperature estimator (no live weather data used)."
    )
    parser.add_argument("--lat", type=float, required=True, help="Latitude in decimal degrees (-90 to 90).")
    parser.add_argument("--lon", type=float, required=True, help="Longitude in decimal degrees (-180 to 180).")
    parser.add_argument("--date", type=str, required=True, help="Target date, YYYY-MM-DD.")
    parser.add_argument("--time", type=str, default="12:00", help="UTC clock time, HH:MM (default 12:00).")
    parser.add_argument("--altitude", type=float, default=0.0, help="Altitude above sea level in metres.")
    parser.add_argument(
        "--distance-to-coast", type=float, default=500.0, help="Approx. distance to nearest coastline in km."
    )
    parser.add_argument("--fahrenheit", action="store_true", help="Also print the result in Fahrenheit.")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    result = estimate_temperature(
        latitude_deg=args.lat,
        longitude_deg=args.lon,
        target_date=parse_date(args.date),
        utc_decimal_hour=parse_clock_time_to_decimal_hour(args.time),
        altitude_m=args.altitude,
        distance_to_coast_km=args.distance_to_coast,
    )

    print(f"\nSPECTRA estimate for ({args.lat}, {args.lon}) on {args.date} at {args.time} UTC")
    print("-" * 60)
    line = f"Estimated temperature      : {result.estimated_temperature_c:.2f} C"
    if args.fahrenheit:
        line += f"  ({celsius_to_fahrenheit(result.estimated_temperature_c):.2f} F)"
    print(line)
    print(f"Daily mean (pre-diurnal)   : {result.daily_mean_temperature_c:.2f} C")
    print(f"Solar elevation            : {result.solar_elevation_deg:.2f} deg")
    print(f"Day length                 : {result.day_length_hours:.2f} hours")
    print(f"Solar declination          : {result.declination_deg:.2f} deg")
    print(f"Clear-sky transmittance    : {result.transmittance:.3f}")
    print(f"Continentality index       : {result.continentality_index:.3f}")
    print(f"Altitude lapse adjustment  : -{result.altitude_adjustment_c:.2f} C")
    print("-" * 60)
    print("Note: this is a climatological / typical-conditions estimate, not a")
    print("real-time measurement — see docs/MATH.md for known limitations.\n")


if __name__ == "__main__":
    main()
