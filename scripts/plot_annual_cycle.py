from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.generate_plots import plot_city_annual_cycle
from src.spectra.locations import find_location

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print('Usage: python scripts/plot_annual_cycle.py "City, Country" <dec_normal_c> <jun_normal_c>')
        sys.exit(1)
    location = find_location(sys.argv[1])
    path = plot_city_annual_cycle(location, dec_normal_c=float(sys.argv[2]), jun_normal_c=float(sys.argv[3]))
    print(f"Saved {path}")
