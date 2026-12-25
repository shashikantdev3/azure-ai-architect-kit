"""Reference solution for Task 07.2. Try the starter first."""

import hashlib


class Refused(ValueError):
    """The answer is no. The text says why, in words that a user understands."""


def fingerprint(plan: dict) -> str:
    """A short code for exactly this text. Change one letter in the plan and the code changes."""
    text = f"{plan['id']}\n{plan['text']}"
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def decide(plan: dict, person: str, approved: bool, code: str, now: int) -> dict:
    """Record a yes or a no, but only if all four checks pass."""
    # 1. Nobody decides twice, and nobody approves a blocked plan.
    if plan["status"] != "waiting":
        raise Refused(f"This plan is {plan['status']}.")
    # 2. Yesterday's plan was written for yesterday's wind.
    if now > plan["expires"]:
        raise Refused("This plan is too old.")
    # 3. Two people, always.
    if person == plan["requested_by"]:
        raise Refused("Somebody else must decide.")
    # 4. The person has read this text, and not an older version of it.
    if code != fingerprint(plan):
        raise Refused("The plan changed after you read it.")
    return plan | {"status": "approved" if approved else "rejected", "decided_by": person}


def act_once(plan: dict, done: dict, action) -> object:
    """Do the action the first time. Later calls get the first result back."""
    if plan["status"] != "approved":
        raise Refused(f"This plan is {plan['status']}.")
    if plan["id"] not in done:
        done[plan["id"]] = action(plan)
    return done[plan["id"]]
