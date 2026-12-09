# SPECTRA

**S**olar **P**hysics-based **E**stimation of **C**limatic **T**emperature and **R**egional **A**tmosphere

SPECTRA estimates the *typical / climatological* near-surface air temperature for any
latitude, longitude, date, and clock time — using orbital mechanics, clear-sky
radiative transfer, and atmospheric thermodynamics alone. It calls no weather
API and ingests no live observation data.

## Honest scope

SPECTRA does not predict the *actual real-time* temperature at a location.
The atmosphere is a chaotic system — its current state (cloud cover, wind,
humidity, weather fronts) can only be known through observation, not derived
from physics alone. SPECTRA estimates the **expected temperature under
clear-sky, average atmospheric conditions** — a climatological baseline, not
a forecast.

## How it works

1. **Solar geometry** — declination, hour angle, solar elevation, day length,
   and 24-hour mean top-of-atmosphere irradiance (FAO-56 / Spencer 1971).
2. **Atmosphere** — ISA barometric pressure, lapse-rate cooling with altitude,
   and clear-sky transmittance via Kasten & Young air mass.
3. **Thermodynamics** — a Stefan-Boltzmann radiative equilibrium baseline,
   adjusted for altitude, then a sinusoidal diurnal cycle scaled by
   continentality.

Full derivations: [`docs/MATH.md`](docs/MATH.md).

## Installation

```bash
git clone https://github.com/sambhavdwivediofficial/spectra.git
cd spectra
pip install -r requirements.txt
```

## Usage

```bash
python cli.py --lat 28.6139 --lon 77.2090 --date 2026-06-15 --time 12:00 --altitude 216
```

## Running tests

```bash
pytest tests/
```

## License

MIT — see [LICENSE](LICENSE).
