"""Reference solution for Task 07.2. Try the starter first."""

import hashlib


class Refused(ValueError):
    pass


def fingerprint(plan: dict) -> str:
    text = f"{plan['id']}\n{plan['text']}"
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def decide(plan: dict, person: str, approved: bool, code: str, now: int) -> dict:
    if plan["status"] != "waiting":
        raise Refused(f"This plan is {plan['status']}.")
    if now > plan["expires"]:
        raise Refused("This plan is too old.")
    if person == plan["requested_by"]:
        raise Refused("Somebody else must decide.")
    if code != fingerprint(plan):
        raise Refused("The plan changed after you read it.")
    return plan | {"status": "approved" if approved else "rejected", "decided_by": person}


def act_once(plan: dict, done: dict, action) -> object:
    if plan["status"] != "approved":
        raise Refused(f"This plan is {plan['status']}.")
    if plan["id"] not in done:
        done[plan["id"]] = action(plan)
    return done[plan["id"]]
