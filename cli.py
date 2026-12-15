from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from datetime import date

from src.spectra import constants as c
from src.spectra.estimator import TemperatureEstimate, estimate_temperature
from src.spectra.locations import Location, find_location, list_all_locations
from src.spectra.utils import celsius_to_fahrenheit, parse_clock_time_to_decimal_hour, parse_date


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="SPECTRA: physics-based climatological temperature estimator (no live weather data used)."
    )
    parser.add_argument("--city", type=str, help='Bundled city name, e.g. "Delhi" or "Delhi, India".')
    parser.add_argument(
        "--compare",
        type=str,
        nargs="+",
        metavar="CITY",
        help='Compare two or more bundled cities side by side, e.g. --compare "Delhi, India" "London, UK".',
    )
    parser.add_argument(
        "--list-cities", action="store_true", help="List every bundled city and exit (ignores all other arguments)."
    )
    parser.add_argument("--lat", type=float, help="Latitude in decimal degrees (-90 to 90).")
    parser.add_argument("--lon", type=float, help="Longitude in decimal degrees (-180 to 180).")
    parser.add_argument("--date", type=str, help="Target date, YYYY-MM-DD. Required unless --list-cities is used.")
    parser.add_argument("--time", type=str, default="12:00", help="Clock time, HH:MM (default 12:00).")
    parser.add_argument(
        "--local-time",
        action="store_true",
        help="Interpret --time as local clock time at each location (default: UTC).",
    )
    parser.add_argument("--altitude", type=float, help="Altitude in metres (overrides --city's bundled value).")
    parser.add_argument(
        "--distance-to-coast", type=float, help="Distance to coastline in km (overrides --city's bundled value)."
    )
    parser.add_argument(
        "--aridity", type=float, help="0 (humid) to 1 (arid desert) (overrides --city's bundled value)."
    )
    parser.add_argument("--utc-offset", type=float, help="UTC offset in hours, needed with --lat/--lon + --local-time.")
    parser.add_argument("--fahrenheit", action="store_true", help="Also print the result in Fahrenheit (text format only).")
    parser.add_argument(
        "--format",
        type=str,
        choices=["text", "json"],
        default="text",
        help="Output format: human-readable text (default) or machine-readable JSON.",
    )
    return parser


def _parse_date_or_exit(date_str: str) -> date:
    try:
        return parse_date(date_str)
    except ValueError:
        print(f"Error: '{date_str}' is not a valid date — use YYYY-MM-DD (e.g. 2026-06-15).", file=sys.stderr)
        sys.exit(1)


def _parse_time_or_exit(time_str: str) -> float:
    try:
        return parse_clock_time_to_decimal_hour(time_str)
    except ValueError:
        print(f"Error: '{time_str}' is not a valid time — use 24-hour HH:MM (e.g. 17:30).", file=sys.stderr)
        sys.exit(1)


def _resolve_utc_hour(clock_hour: float, local_time: bool, utc_offset: float | None) -> float:
    if not local_time:
        return clock_hour
    if utc_offset is None:
        print(
            "Error: --local-time needs a known UTC offset — use --city/--compare, "
            "or pass --utc-offset with --lat/--lon.",
            file=sys.stderr,
        )
        sys.exit(1)
    if not -12.0 <= utc_offset <= 14.0:
        print(f"Error: --utc-offset {utc_offset} is outside real UTC offsets [-12, 14].", file=sys.stderr)
        sys.exit(1)
    return (clock_hour - utc_offset) % 24.0


def _estimate_to_dict(
    place_label: str, date_str: str, time_label: str, result: TemperatureEstimate
) -> dict[str, object]:
    payload: dict[str, object] = {
        "location": place_label,
        "date": date_str,
        "time": time_label,
        "validated_mae_c": c.VALIDATED_MAE_C,
    }
    payload.update(asdict(result))
    return payload


def print_city_list() -> None:
    locations = list_all_locations()
    print(f"\n{len(locations)} bundled cities (no live lookup — use --lat/--lon for anywhere else):\n")
    for location in sorted(locations, key=lambda loc: loc.name):
        print(f"  {location.name}, {location.country}")
    print()


def run_compare(city_queries: list[str], args: argparse.Namespace) -> None:
    locations: list[Location] = []
    for query in city_queries:
        try:
            locations.append(find_location(query))
        except LookupError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            sys.exit(1)

    clock_hour = _parse_time_or_exit(args.time)
    target_date = _parse_date_or_exit(args.date)
    time_label = f"{args.time} {'local' if args.local_time else 'UTC'}"

    rows = []
    for location in locations:
        utc_decimal_hour = _resolve_utc_hour(clock_hour, args.local_time, location.utc_offset_hours)
        try:
            result = estimate_temperature(
                latitude_deg=location.latitude_deg,
                longitude_deg=location.longitude_deg,
                target_date=target_date,
                utc_decimal_hour=utc_decimal_hour,
                altitude_m=args.altitude if args.altitude is not None else location.altitude_m,
                distance_to_coast_km=args.distance_to_coast
                if args.distance_to_coast is not None
                else location.distance_to_coast_km,
                aridity_index=args.aridity if args.aridity is not None else location.aridity_index,
            )
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            sys.exit(1)
        rows.append((location, result))

    sorted_rows = sorted(rows, key=lambda r: r[1].estimated_temperature_c, reverse=True)

    if args.format == "json":
        payload = [
            _estimate_to_dict(f"{location.name}, {location.country}", args.date, time_label, result)
            for location, result in sorted_rows
        ]
        print(json.dumps(payload, indent=2))
        return

    print(f"\nSPECTRA comparison on {args.date} at {time_label}  (typical accuracy: +/-{c.VALIDATED_MAE_C:.1f} C)")
    print("-" * 78)
    header = f"{'Location':<26}{'Estimate (C)':>14}{'Day mean (C)':>14}{'Solar elev':>12}{'Day length':>12}"
    print(header)
    print("-" * 78)
    for location, result in sorted_rows:
        place = f"{location.name}, {location.country}"
        temp_str = f"{result.estimated_temperature_c:.2f}"
        if args.fahrenheit:
            temp_str += f" ({celsius_to_fahrenheit(result.estimated_temperature_c):.1f}F)"
        print(
            f"{place:<26}{temp_str:>14}{result.daily_mean_temperature_c:>14.2f}"
            f"{result.solar_elevation_deg:>11.1f}°{result.day_length_hours:>11.1f}h"
        )
    print("-" * 78)
    warmest, coolest = sorted_rows[0][0], sorted_rows[-1][0]
    spread = sorted_rows[0][1].estimated_temperature_c - sorted_rows[-1][1].estimated_temperature_c
    print(f"Warmest: {warmest.name}  |  Coolest: {coolest.name}  |  Spread: {spread:.1f} C\n")


def run_single(args: argparse.Namespace) -> None:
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
        print("Error: provide --city, --compare, --list-cities, or both --lat and --lon.", file=sys.stderr)
        sys.exit(1)

    clock_hour = _parse_time_or_exit(args.time)
    utc_decimal_hour = _resolve_utc_hour(clock_hour, args.local_time, utc_offset)

    try:
        result = estimate_temperature(
            latitude_deg=latitude,
            longitude_deg=longitude,
            target_date=_parse_date_or_exit(args.date),
            utc_decimal_hour=utc_decimal_hour,
            altitude_m=altitude,
            distance_to_coast_km=distance_to_coast,
            aridity_index=aridity,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    time_label = f"{args.time} {'local' if args.local_time else 'UTC'}"

    if args.format == "json":
        print(json.dumps(_estimate_to_dict(place_label, args.date, time_label, result), indent=2))
        return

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
    print(f"Altitude lapse adjustment  : {result.altitude_adjustment_c:+.2f} C")
    print(f"Aridity adjustment         : {result.aridity_adjustment_c:+.2f} C")
    print("-" * 60)
    print("Note: this is a climatological / typical-conditions estimate, not a")
    print("real-time measurement — see docs/WHITEPAPER.md for known limitations.\n")


def main() -> None:
    args = build_parser().parse_args()

    if args.list_cities:
        print_city_list()
        return

    if not args.date:
        print("Error: --date is required (unless using --list-cities).", file=sys.stderr)
        sys.exit(1)

    if args.compare:
        if len(args.compare) < 2:
            print("Error: --compare needs at least two cities.", file=sys.stderr)
            sys.exit(1)
        run_compare(args.compare, args)
    else:
        run_single(args)


if __name__ == "__main__":
    main()
