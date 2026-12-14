"""Unit tests for the CLI's argument resolution and comparison logic."""

import subprocess
import sys


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "cli.py", *args], capture_output=True, text=True, cwd="."
    )


def test_single_city_runs_successfully():
    result = run_cli("--city", "Delhi, India", "--date", "2026-06-15")
    assert result.returncode == 0
    assert "SPECTRA estimate for Delhi, India" in result.stdout


def test_compare_two_cities_runs_successfully():
    result = run_cli("--compare", "Delhi, India", "Oslo, Norway", "--date", "2026-06-15")
    assert result.returncode == 0
    assert "SPECTRA comparison" in result.stdout
    assert "Warmest:" in result.stdout
    assert "Coolest:" in result.stdout


def test_compare_with_single_city_fails():
    result = run_cli("--compare", "Delhi, India", "--date", "2026-06-15")
    assert result.returncode == 1
    assert "at least two cities" in result.stderr


def test_unknown_city_fails_with_clear_error():
    result = run_cli("--city", "Atlantis", "--date", "2026-06-15")
    assert result.returncode == 1
    assert "not found" in result.stderr
