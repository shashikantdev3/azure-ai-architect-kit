"""Tests for Task 15.3.

  pytest modules/15-architecture-practice/starter -x

It tests your starter file. CI sets STARTER_IMPL=solution to test solution.py.
"""

import importlib
import os
import sys
from pathlib import Path

import pytest
from pytest import approx

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "design_starter"
)

FERNHOLLOW = [0.9995, 0.999, 0.999]  # Container Apps, AI Search, models


def test_a_chain_is_weaker_than_its_weakest_part():
    assert impl.in_a_row(FERNHOLLOW) == approx(0.9975, abs=1e-5)
    assert impl.in_a_row(FERNHOLLOW) < min(FERNHOLLOW)


def test_nothing_needed_means_nothing_can_fail():
    assert impl.in_a_row([]) == 1.0


@pytest.mark.parametrize(
    ("availability", "days", "minutes"),
    [(0.999, 30, 43.2), (0.9999, 30, 4.32), (0.99, 1, 14.4), (1.0, 30, 0)],
)
def test_minutes_of_downtime(availability, days, minutes):
    assert impl.minutes_down(availability, days) == approx(minutes)


def test_a_second_region_helps_until_the_door_is_the_limit():
    region = impl.in_a_row(FERNHOLLOW)
    both = impl.two_regions(region, front_door=0.9999)
    assert region < both < 0.9999
    assert impl.minutes_down(both) == approx(4.6, abs=0.1)


def test_two_bad_regions_stay_bad():
    assert impl.two_regions(0.5, front_door=1.0) == approx(0.75)


def test_the_load_in_the_busiest_hour():
    assert impl.tokens_per_minute(300, 10, 2150, 0.2) == approx(21_500)
