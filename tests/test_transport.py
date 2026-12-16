import datetime

from src.spectra.solar import day_of_year
from src.spectra.transport import annual_mean_temperature_k_for, run_annual_cycle, temperature_k_for


def test_equator_warmer_than_poles_in_annual_mean():
    equator = annual_mean_temperature_k_for(0.0)
    north_pole = annual_mean_temperature_k_for(90.0)
    south_pole = annual_mean_temperature_k_for(-90.0)
    assert equator > north_pole
    assert equator > south_pole


def test_poles_do_not_crash_and_stay_within_plausible_bounds():
    # Exercises the interpolation boundary-clamp branches at the exact poles,
    # which no bundled city's latitude reaches on its own.
    n = day_of_year(datetime.date(2026, 6, 15))
    north_pole_k = temperature_k_for(90.0, n)
    south_pole_k = temperature_k_for(-90.0, n)
    assert 200.0 < north_pole_k < 320.0
    assert 200.0 < south_pole_k < 320.0


def test_annual_mean_is_between_the_years_extremes():
    lat = 45.0
    annual_mean = annual_mean_temperature_k_for(lat)
    june = temperature_k_for(lat, day_of_year(datetime.date(2026, 6, 15)))
    december = temperature_k_for(lat, day_of_year(datetime.date(2026, 12, 15)))
    assert min(june, december) <= annual_mean <= max(june, december) + 1e-6


def test_result_is_cached_and_deterministic():
    n = day_of_year(datetime.date(2026, 3, 1))
    first = temperature_k_for(28.6139, n)
    second = temperature_k_for(28.6139, n)
    assert first == second

def test_annual_cycle_is_computed_quickly():
    import time

    run_annual_cycle.cache_clear()
    start = time.monotonic()
    run_annual_cycle(0.333, 2.5)  # an eps/kappa pair unlikely to be cached already
    elapsed = time.monotonic() - start
    assert elapsed < 0.5, f"run_annual_cycle took {elapsed:.2f}s — check for redundant per-day recomputation"
