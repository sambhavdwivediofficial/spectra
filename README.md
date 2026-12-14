# SPECTRA

![Tests](https://github.com/sambhavdwivediofficial/spectra/actions/workflows/tests.yml/badge.svg)

**S**olar **P**hysics-based **E**stimation of **C**limatic **T**emperature and **R**egional **A**tmosphere

SPECTRA estimates the *typical / climatological* near-surface air temperature
for any latitude, longitude, date, and clock time — using orbital mechanics,
radiative transfer, a latitudinal heat-transport model, and a handful of
static geographic/climatological facts. It calls no weather API and ingests
no live observation data.

## Honest scope

SPECTRA does not predict the *actual real-time* temperature at a location.
The atmosphere is a chaotic system — its current state (cloud cover, wind,
humidity, weather fronts) can only be known through observation, not derived
from physics alone. SPECTRA estimates the **expected temperature under
typical conditions** — a climatological baseline, not a forecast. Validated
against 13 real climate normals spanning both hemispheres, desert to
rainforest to polar, it currently runs about 1.4°C MAE.

## How it works

1. **Solar geometry** — declination, hour angle, solar elevation, day length,
   and top-of-atmosphere irradiance (FAO-56 / Spencer 1971).
2. **Atmosphere & albedo** — clear-sky transmittance (Kasten & Young air
   mass), and a latitude-dependent ice-albedo feedback.
3. **Heat transport** — a 1D latitudinal energy-balance model (Budyko 1969 /
   Sellers 1969 / North 1975 style): local radiative balance alone is
   drastically wrong at mid-to-high latitudes, so 36 latitude bands exchange
   heat with the global mean to approximate real atmospheric/oceanic
   circulation.
4. **Coastal seasonal damping** — a location's distance from the coast
   scales how much of its latitude's seasonal swing actually reaches it.
5. **Aridity correction** — dry locations lose little energy to
   evapotranspiration, so more of it shows up as sensible heat; a static
   per-city aridity index nudges the estimate accordingly.
6. **Altitude & diurnal cycle** — standard lapse rate, plus a day/night
   sinusoid scaled by continentality.

Full derivations and known limitations: [`docs/WHITEPAPER.md`](docs/WHITEPAPER.md).

## Validating accuracy

```bash
python scripts/validate_accuracy.py       # compares against known climate normals
python scripts/calibrate_emissivity.py    # grid-searches the model's tuning constants
python scripts/generate_plots.py          # regenerates docs/images/
```

## Usage

```bash
python cli.py --city "Delhi, India" --date 2026-06-15 --time 17:30 --local-time
python cli.py --lat 28.6139 --lon 77.2090 --date 2026-06-15 --time 12:00 --altitude 216
python cli.py --compare "Delhi, India" "London, UK" "Singapore" --date 2026-06-15 --time 12:00 --local-time
```

For scripting or piping into another tool, add `--format json`.

## Running tests

```bash
pytest tests/
```

## License

MIT — see [`LICENSE`](LICENSE).
