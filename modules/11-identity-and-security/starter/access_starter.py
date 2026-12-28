"""Task 11.1: three small checks that decide who gets in, and one extra. Fill in the TODOs.

Azure does all of them for you. Write each once, and you know what the settings do.
"""

import base64  # noqa: F401
import json  # noqa: F401

ROLE_CLAIM = "roles"
ACTIONS = {
    "Technician": {"ask"},
    "Approver": {"ask", "approve"},
    "Auditor": {"read_log"},
}


def roles_of(header: str | None) -> set[str]:
    """TODO: read the roles from the header that Azure's built-in sign-in adds to a request.

    The header X-MS-CLIENT-PRINCIPAL is Base64 of JSON such as
        {"claims": [{"typ": "name", "val": "Mia"}, {"typ": "roles", "val": "Approver"}]}
    Return every "val" whose "typ" is ROLE_CLAIM. No header, or a header you cannot read:
    return an empty set. Never raise.
    """
    raise NotImplementedError("Task 11.1")


def may(roles: set[str], action: str) -> bool:
    """TODO: True if at least one of the roles allows the action (see ACTIONS).

    A role that is not in ACTIONS allows nothing.
    """
    raise NotImplementedError("Task 11.1")


def nsg_allows(rules: list[dict], source: str, port: int) -> bool:
    """TODO: decide like a network security group.

    A rule: {"priority": 100, "source": "apps", "port": 443, "access": "Allow"}.
    "*" as source or port matches everything. Go from the LOWEST priority number up; the first
    rule that matches decides, and later rules are not read. No match: the answer is False.
    """
    raise NotImplementedError("Task 11.1")


# ---- You can stop here. The rest is extra. ----


def resolve(name: str, public_dns: dict[str, str], private_zones: dict[str, dict[str, str]]):
    """TODO: find the address of a service that has a private endpoint.

    public_dns maps a name to an address, or to another name (an alias). Example:
        "x.blob.core.windows.net"             -> "x.privatelink.blob.core.windows.net"
        "x.privatelink.blob.core.windows.net" -> "20.60.1.1"
    private_zones holds the zones linked to your network: zone name -> {host: address}. Example:
        {"privatelink.blob.core.windows.net": {"x": "10.50.2.4"}}

    Repeat these steps:
      1. Does the name end with "." + one of the private zones? Then only this zone counts:
         return the address of the host (the part before the zone), or None if it is not there.
      2. Otherwise look into public_dns. The name is not there: return None.
      3. What you found starts with a digit? It is an address. Return it.
      4. If not, it is an alias. Go back to step 1 with the new name.
    """
    raise NotImplementedError("Task 11.1")
