from __future__ import annotations

import json
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Location:
    name: str
    country: str
    latitude_deg: float
    longitude_deg: float
    altitude_m: float
    utc_offset_hours: float
    distance_to_coast_km: float
    aridity_index: float


_DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "cities.json")


def _load_all() -> list[Location]:
    with open(_DATA_PATH, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return [Location(**entry) for entry in raw]


def find_location(query: str) -> Location:
    """Look up a bundled city by name, optionally disambiguated as 'City, Country'.

    Raises LookupError listing known cities if nothing matches — SPECTRA
    ships only a small fixed set, not a full gazetteer.
    """
    query_parts = [p.strip().lower() for p in query.split(",")]
    city_query = query_parts[0]
    country_query = query_parts[1] if len(query_parts) > 1 else None

    locations = _load_all()
    matches = [loc for loc in locations if loc.name.lower() == city_query]
    if country_query:
        country_matches = [loc for loc in matches if loc.country.lower() == country_query]
        matches = country_matches or matches

    if not matches:
        known = ", ".join(sorted({loc.name for loc in locations}))
        raise LookupError(
            f"'{query}' not found in SPECTRA's bundled city list. "
            f"Known cities: {known}. Use --lat/--lon instead for any other location."
        )
    return matches[0]

def list_all_locations() -> list[Location]:
    """Returns every bundled city, for discoverability (e.g. CLI's --list-cities)."""
    return _load_all()
