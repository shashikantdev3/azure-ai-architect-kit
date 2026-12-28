"""Tests for Task 11.1.

  pytest modules/11-identity-and-security/starter -x

It tests your starter file. CI sets STARTER_IMPL=solution to test solution.py.
"""

import base64
import importlib
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "access_starter"
)


def header(*roles: str) -> str:
    claims = [{"typ": "name", "val": "Mia"}] + [{"typ": "roles", "val": r} for r in roles]
    return base64.b64encode(json.dumps({"claims": claims}).encode()).decode()


def test_roles_come_from_the_header():
    assert impl.roles_of(header("Technician", "Approver")) == {"Technician", "Approver"}
    assert impl.roles_of(header()) == set()


@pytest.mark.parametrize("bad", [None, "", "not base64!", base64.b64encode(b"{}").decode()])
def test_a_missing_or_broken_header_gives_no_role(bad):
    assert impl.roles_of(bad) == set()


def test_what_a_role_may_do():
    assert impl.may({"Technician"}, "ask")
    assert not impl.may({"Technician"}, "approve")
    assert impl.may({"Technician", "Approver"}, "approve")
    assert not impl.may({"Admin"}, "ask"), "an unknown role allows nothing"
    assert not impl.may(set(), "ask")


RULES = [
    {"priority": 4000, "source": "*", "port": "*", "access": "Deny"},
    {"priority": 100, "source": "apps", "port": 443, "access": "Allow"},
]


def test_the_lowest_number_wins():
    assert impl.nsg_allows(RULES, "apps", 443)
    assert not impl.nsg_allows(RULES, "apps", 22)
    assert not impl.nsg_allows(RULES, "laptop", 443)
    first = {"priority": 50, "source": "apps", "port": "*", "access": "Deny"}
    assert not impl.nsg_allows([*RULES, first], "apps", 443)
    assert not impl.nsg_allows([], "apps", 443)


ZONE = "privatelink.blob.core.windows.net"
PUBLIC = {
    "docs.blob.core.windows.net": f"docs.{ZONE}",
    f"docs.{ZONE}": "20.60.1.1",
    "partner.blob.core.windows.net": f"partner.{ZONE}",
    f"partner.{ZONE}": "20.60.9.9",
    "example.com": "93.184.0.1",
}


def test_without_a_linked_zone_you_get_the_public_address():
    assert impl.resolve("docs.blob.core.windows.net", PUBLIC, {}) == "20.60.1.1"


def test_with_a_linked_zone_you_get_the_private_address():
    zones = {ZONE: {"docs": "10.50.2.4"}}
    assert impl.resolve("docs.blob.core.windows.net", PUBLIC, zones) == "10.50.2.4"
    assert impl.resolve("example.com", PUBLIC, zones) == "93.184.0.1"


def test_a_linked_zone_hides_names_it_does_not_know():
    """The classic surprise: a partner's storage account stops working for you."""
    zones = {ZONE: {"docs": "10.50.2.4"}}
    assert impl.resolve("partner.blob.core.windows.net", PUBLIC, zones) is None
    assert impl.resolve("nobody.example", PUBLIC, zones) is None
