from __future__ import annotations

import argparse
import sys

from src.spectra import constants as c
from src.spectra.estimator import estimate_temperature
from src.spectra.locations import find_location
from src.spectra.utils import celsius_to_fahrenheit, parse_clock_time_to_decimal_hour, parse_date


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="SPECTRA: physics-based climatological temperature estimator (no live weather data used)."
    )
    parser.add_argument("--city", type=str, help='Bundled city name, e.g. "Delhi" or "Delhi, India".')
    parser.add_argument("--lat", type=float, help="Latitude in decimal degrees (-90 to 90).")
    parser.add_argument("--lon", type=float, help="Longitude in decimal degrees (-180 to 180).")
    parser.add_argument("--date", type=str, required=True, help="Target date, YYYY-MM-DD.")
    parser.add_argument("--time", type=str, default="12:00", help="Clock time, HH:MM (default 12:00).")
    parser.add_argument(
        "--local-time",
        action="store_true",
        help="Interpret --time as local clock time at the location (default: UTC).",
    )
    parser.add_argument("--altitude", type=float, help="Altitude in metres (overrides --city's bundled value).")
    parser.add_argument(
        "--distance-to-coast", type=float, help="Distance to coastline in km (overrides --city's bundled value)."
    )
    parser.add_argument(
        "--aridity", type=float, help="0 (humid) to 1 (arid desert) (overrides --city's bundled value)."
    )
    parser.add_argument("--utc-offset", type=float, help="UTC offset in hours, needed with --lat/--lon + --local-time.")
    parser.add_argument("--fahrenheit", action="store_true", help="Also print the result in Fahrenheit.")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.city:
        try:
            location = find_location(args.city)
        except LookupError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            sys.exit(1)
        latitude, longitude = location.latitude_deg, location.longitude_deg
        altitude = args.altitude if args.altitude is not None else location.altitude_m
        distance_to_coast = args.distance_to_coast if args.distance_to_coast is not None else location.distance_to_coast_km
        aridity = args.aridity if args.aridity is not None else location.aridity_index
        utc_offset = location.utc_offset_hours
        place_label = f"{location.name}, {location.country}"
    elif args.lat is not None and args.lon is not None:
        latitude, longitude = args.lat, args.lon
        altitude = args.altitude if args.altitude is not None else 0.0
        distance_to_coast = args.distance_to_coast if args.distance_to_coast is not None else 500.0
        aridity = args.aridity if args.aridity is not None else c.REFERENCE_ARIDITY_INDEX
        utc_offset = args.utc_offset
        place_label = f"({args.lat}, {args.lon})"
    else:
        print("Error: provide either --city or both --lat and --lon.", file=sys.stderr)
        sys.exit(1)

    clock_hour = parse_clock_time_to_decimal_hour(args.time)
    if args.local_time:
        if utc_offset is None:
            print(
                "Error: --local-time needs a known UTC offset — use --city, "
                "or pass --utc-offset with --lat/--lon.",
                file=sys.stderr,
            )
            sys.exit(1)
        utc_decimal_hour = (clock_hour - utc_offset) % 24.0
    else:
        utc_decimal_hour = clock_hour

    result = estimate_temperature(
        latitude_deg=latitude,
        longitude_deg=longitude,
        target_date=parse_date(args.date),
        utc_decimal_hour=utc_decimal_hour,
        altitude_m=altitude,
        distance_to_coast_km=distance_to_coast,
        aridity_index=aridity,
    )

    time_label = f"{args.time} {'local' if args.local_time else 'UTC'}"
    print(f"\nSPECTRA estimate for {place_label} on {args.date} at {time_label}")
    print("-" * 60)
    line = f"Estimated temperature      : {result.estimated_temperature_c:.2f} C (typical accuracy: +/-{c.VALIDATED_MAE_C:.1f} C)"
    if args.fahrenheit:
        line += f"  ({celsius_to_fahrenheit(result.estimated_temperature_c):.2f} F)"
    print(line)
    print(f"Daily mean (pre-diurnal)   : {result.daily_mean_temperature_c:.2f} C")
    print(f"Solar elevation            : {result.solar_elevation_deg:.2f} deg")
    print(f"Day length                 : {result.day_length_hours:.2f} hours")
    print(f"Solar declination          : {result.declination_deg:.2f} deg")
    print(f"Clear-sky transmittance    : {result.transmittance:.3f}")
    print(f"Surface albedo (lat-based) : {result.albedo:.3f}")
    print(f"Continentality index       : {result.continentality_index:.3f}")
    print(f"Altitude lapse adjustment  : -{result.altitude_adjustment_c:.2f} C")
    print(f"Aridity adjustment         : {result.aridity_adjustment_c:+.2f} C")
    print("-" * 60)
    print("Note: this is a climatological / typical-conditions estimate, not a")
    print("real-time measurement — see docs/WHITEPAPER.md for known limitations.\n")


if __name__ == "__main__":
    main()
