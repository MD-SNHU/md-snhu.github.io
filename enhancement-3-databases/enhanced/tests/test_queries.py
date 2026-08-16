"""Tests for the rescue profile query builder."""

import pytest

from dashboard.queries import RESCUE_PROFILES, RESET, build_rescue_query


def test_reset_returns_empty_query():
    assert build_rescue_query(RESET) == {}


def test_water_rescue_query():
    query = build_rescue_query("Water Rescue")
    assert query["animal_type"] == "Dog"
    assert query["sex_upon_outcome"] == "Intact Female"
    assert "Newfoundland" in query["breed"]["$in"]
    assert query["age_upon_outcome_in_weeks"] == {"$gte": 26, "$lte": 156}


def test_every_profile_builds_a_valid_query():
    for name in RESCUE_PROFILES:
        query = build_rescue_query(name)
        assert query["animal_type"] == "Dog"
        assert "$in" in query["breed"]


def test_unknown_profile_raises_valueerror():
    # ENHANCEMENT (DB): unknown profile names are validated now
    # instead of falling through to a KeyError.
    with pytest.raises(ValueError):
        build_rescue_query("Unknown Rescue Profile Test")