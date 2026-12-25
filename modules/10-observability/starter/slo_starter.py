"""Task 10.3: turn request records into a decision. Fill in the TODOs.

A record is a dict, like a row of the AppRequests table in Log Analytics:

    {"ms": 1200, "status": 200, "count": 1, "filtered": False}

`count` matters. Under load Azure keeps only some records (sampling). A record with count 20
stands for 20 requests, so add up `count`; never count the rows.
"""


def is_failure(record: dict) -> bool:
    """TODO: True when the app failed the user: status 500 or higher, or 429 (too busy).

    A mistake in the request (other 4xx) is not our failure. A question that the safety filter
    stopped (`filtered`) is not a failure either, whatever the status: the app did its job.
    """
    raise NotImplementedError("Task 10.3")


def success_rate(records: list[dict]) -> float:
    """TODO: share of requests that did not fail, using `count`. No records: return 1.0."""
    raise NotImplementedError("Task 10.3")


def p95(records: list[dict]) -> float:
    """TODO: the time in ms that 95% of the requests do not exceed.

    Sort by "ms", then walk up and add `count` until you have reached 95% of all requests.
    Return the "ms" of the record where that happens. No records: return 0.0.
    """
    raise NotImplementedError("Task 10.3")


def budget_left(records: list[dict], target: float) -> float:
    """TODO: how much of the error budget is left: 1.0 = all, 0.0 = used up, below 0 = overspent.

    With target 0.99 and 1,000 requests, 10 may fail. If 4 failed, 0.6 of the budget is left.
    No records: return 1.0.
    """
    raise NotImplementedError("Task 10.3")
