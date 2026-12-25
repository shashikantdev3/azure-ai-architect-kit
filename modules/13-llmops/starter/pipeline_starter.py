"""Task 13.3: three decisions of a delivery pipeline. Fill in the TODOs."""


def subject(repo: str, environment: str, owner_id: int | None = None, repo_id: int | None = None):
    """TODO: the name under which a GitHub job introduces itself to Azure.

    Older repositories:            repo:ORG/REPO:environment:NAME
    Created after 15 July 2026:    repo:ORG@OWNER_ID/REPO@REPO_ID:environment:NAME

    `repo` is "ORG/REPO". Use the second form when both ids are given.
    """
    raise NotImplementedError("Task 13.3")


def trusts(credential: dict, token: dict) -> bool:
    """TODO: does Azure accept this job?

    All three must be exactly equal, including upper and lower case:
        credential["issuer"]   and token["iss"]
        credential["subject"]  and token["sub"]
        credential["audience"] and token["aud"]
    A value that is missing on either side means no.
    """
    raise NotImplementedError("Task 13.3")


STEPS = [0, 10, 50, 100]  # percent of the users who get the new version


def next_step(now: int, requests: int, errors: int, old_error_rate: float) -> int:
    """TODO: the next percentage in a careful rollout.

    - Fewer than 100 requests on the new version: stay where you are; you know too little.
    - Error rate of the new version more than 0.01 above the old one: go back to 0.
    - Otherwise: the next number in STEPS. At 100, stay at 100.
    Exception: at 0 percent the new version has no requests yet, so go to the first step.
    """
    raise NotImplementedError("Task 13.3")
