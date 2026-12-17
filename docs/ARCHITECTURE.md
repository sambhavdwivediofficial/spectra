# SPECTRA Architecture

This describes how the code is organized and how data flows through it.
For the physics itself, see [`WHITEPAPER.md`](WHITEPAPER.md). For usage,
see the top-level [`README.md`](../README.md).

## Module dependency graph

```
data/cities.json
       │
       ▼
src/spectra/locations.py  (offline city lookup — no network)
       │
       ▼
cli.py  ──────────────────────────────────────────────┐
       │                                               │
       ▼                                               ▼
src/spectra/estimator.py  ◄── ties everything   scripts/validate_accuracy.py
       │       together                         scripts/calibrate_emissivity.py
       │                                         scripts/generate_plots.py
       ├──► solar.py          (declination, elevation, day length)
       ├──► atmosphere.py     (pressure, clear-sky transmittance)
       ├──► geography.py      (albedo, continentality, input validation)
       ├──► transport.py      (latitudinal heat-transport EBM)
       │        └──► solar.py, atmosphere.py, geography.py
       └──► thermodynamics.py (diurnal day/night cycle)
```

`constants.py` holds every tunable number and is imported by nearly every
module above it; `utils.py` holds small, dependency-free helpers (date/time
parsing, unit conversion) used by `cli.py`.

## Request flow for a single estimate

1. `cli.py` resolves a location (`--city` → `locations.find_location`, or
   raw `--lat`/`--lon`) and a UTC decimal hour (`utils.parse_clock_time_to_decimal_hour`,
   adjusted for `--local-time` if given).
2. `estimator.estimate_temperature` is the single entry point everything
   else calls through. It:
   - validates the inputs (`geography.validate_coordinates`,
     `validate_aridity_index`, `validate_altitude_m`) — invalid input raises
     `ValueError`, which `cli.py` catches and reports, never crashes raw.
   - gets the day's and the year's settled latitude-band temperature from
     `transport.py` (the heat-transport baseline).
   - scales that day's deviation from the annual mean by how coastal the
     location is (`geography.continentality_index`).
   - adjusts for altitude (`atmosphere.lapse_rate_adjustment_c`) and
     aridity (`constants.ARIDITY_WARMING_COEFFICIENT_C`).
   - adds a diurnal day/night swing (`thermodynamics.diurnal_temperature_offset_c`).
3. `cli.py` formats the resulting `TemperatureEstimate` as text or JSON.

## Why `transport.py` is cached

`transport.run_annual_cycle` integrates a 36-band system forward for several
simulated years — the expensive part of the whole pipeline. It is decorated
with `@lru_cache`, keyed on `(eps, kappa)`, because the result depends on
nothing else: every query for any city, date, or time reuses the same
settled annual cycle once it's been computed for the current
`EFFECTIVE_EMISSIVITY` / `HEAT_TRANSPORT_KAPPA_W_M2_K` pair. This is also
why `scripts/calibrate_emissivity.py` can grid-search dozens of (eps, kappa)
pairs without recomputing shared sub-results across the same pair.

## Adding a new bundled city

1. Add an entry to `data/cities.json` with real `latitude_deg`,
   `longitude_deg`, `altitude_m`, `utc_offset_hours`, `distance_to_coast_km`,
   and `aridity_index` (see `WHITEPAPER.md` section 7a/7b for what the last
   two mean).
2. To use it for validation, add matching `ValidationCase` entries (June
   *and* December — a single-season fit risks overfitting that season, see
   `WHITEPAPER.md` section 10) to `scripts/validate_accuracy.py` with a
   real climate-normal source cited in `source_note`.
3. Re-run `scripts/calibrate_emissivity.py` only if you're deliberately
   recalibrating — adding one or two cities to a 23-city validation set
   should not materially move the existing constants; if it does, that's
   worth investigating before accepting the new best-fit blindly.
