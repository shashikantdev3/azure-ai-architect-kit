"""Reference solution for Task 11.1. Try the starter first."""

import base64
import json

ROLE_CLAIM = "roles"
ACTIONS = {
    "Technician": {"ask"},
    "Approver": {"ask", "approve"},
    "Auditor": {"read_log"},
}


def roles_of(header: str | None) -> set[str]:
    try:
        claims = json.loads(base64.b64decode(header or "", validate=True))["claims"]
        return {claim["val"] for claim in claims if claim["typ"] == ROLE_CLAIM}
    except (ValueError, KeyError, TypeError):
        return set()


def may(roles: set[str], action: str) -> bool:
    return any(action in ACTIONS.get(role, set()) for role in roles)


def nsg_allows(rules: list[dict], source: str, port: int) -> bool:
    for rule in sorted(rules, key=lambda r: r["priority"]):
        if rule["source"] in ("*", source) and rule["port"] in ("*", port):
            return rule["access"] == "Allow"
    return False


def resolve(name: str, public_dns: dict[str, str], private_zones: dict[str, dict[str, str]]):
    while True:
        for zone, hosts in private_zones.items():
            if name.endswith("." + zone):
                return hosts.get(name.removesuffix("." + zone))
        target = public_dns.get(name)
        if target is None or target[0].isdigit():
            return target
        name = target
