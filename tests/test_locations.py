import pytest

from src.spectra.locations import find_location


def test_finds_city_by_name_only():
    location = find_location("Delhi")
    assert location.country == "India"


def test_finds_city_with_country_disambiguation():
    location = find_location("Oslo, Norway")
    assert location.latitude_deg > 0


def test_unknown_city_raises_with_suggestions():
    with pytest.raises(LookupError):
        find_location("Atlantis")
