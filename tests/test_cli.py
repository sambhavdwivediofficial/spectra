"""Unit tests for the CLI's argument resolution, comparison, and output formats."""

import json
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


def test_single_city_json_output_is_valid_and_has_expected_fields():
    result = run_cli("--city", "Delhi, India", "--date", "2026-06-15", "--format", "json")
    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["location"] == "Delhi, India"
    assert "estimated_temperature_c" in payload
    assert "validated_mae_c" in payload


def test_compare_json_output_is_a_list_sorted_by_temperature():
    result = run_cli(
        "--compare", "Delhi, India", "Oslo, Norway", "--date", "2026-06-15", "--format", "json"
    )
    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert isinstance(payload, list)
    assert len(payload) == 2
    assert payload[0]["estimated_temperature_c"] >= payload[1]["estimated_temperature_c"]


def test_invalid_utc_offset_fails_cleanly():
    result = run_cli(
        "--lat", "28.6", "--lon", "77.2", "--date", "2026-06-15",
        "--local-time", "--utc-offset", "30",
    )
    assert result.returncode == 1
    assert "Error:" in result.stderr

def test_exact_pole_via_cli_runs_without_crashing():
    result = run_cli("--lat", "90", "--lon", "0", "--date", "2026-06-21", "--format", "json")
    assert result.returncode == 0
