"""Task 07.2: an approval that cannot be tricked. Fill in the TODOs.

A plan is a dict:

    {"id": "V-1", "requested_by": "ana", "status": "waiting",
     "text": "Replace the yaw motor on T-07", "expires": 100}

`now` and `expires` are plain numbers (seconds), so the tests need no real clock.
"""


class Refused(ValueError):
    """Raise this when a decision or an action is not allowed."""


def fingerprint(plan: dict) -> str:
    """Return a short code that depends on plan["id"] and plan["text"].

    TODO: hash both values with hashlib.sha256 and return the first 8 hex characters.
    The status must NOT change the code. Put a separator between the two values.
    """
    raise NotImplementedError("Task 07.2")


def decide(plan: dict, person: str, approved: bool, code: str, now: int) -> dict:
    """Return a NEW plan with status "approved" or "rejected" and "decided_by".

    TODO: raise Refused when
      1. the plan is not "waiting"
      2. now is later than plan["expires"]
      3. the person is the one who asked for the plan
      4. the code is not the fingerprint of this plan
    """
    raise NotImplementedError("Task 07.2")


def act_once(plan: dict, done: dict, action) -> object:
    """Run action(plan) for an approved plan, at most once for each plan id.

    `done` maps a plan id to the result of its action.
    TODO: raise Refused if the plan is not approved. If the id is in `done`, return the saved
    result and do not run the action again.
    """
    raise NotImplementedError("Task 07.2")
