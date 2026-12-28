"""Reference solution for Task 10.3. Try the starter first."""


def is_failure(record: dict) -> bool:
    """Did the app let the user down?"""
    # The safety filter stopped a bad question. That is the app doing its job.
    if record.get("filtered"):
        return False
    # 500 and above: the app broke. 429: too many questions, the user got no answer.
    return record["status"] >= 500 or record["status"] == 429


def success_rate(records: list[dict]) -> float:
    """The share of questions that worked. One record can stand for many questions (count)."""
    total = sum(record["count"] for record in records)
    failed = sum(record["count"] for record in records if is_failure(record))
    return 1 - failed / total if total else 1.0


def p95(records: list[dict]) -> float:
    """95 of 100 questions were at least this fast."""
    total, reached = sum(record["count"] for record in records), 0
    # Walk from the fastest to the slowest until 95% of all questions are behind us.
    for record in sorted(records, key=lambda r: r["ms"]):
        reached += record["count"]
        if reached >= 0.95 * total:
            return record["ms"]
    return 0.0


def budget_left(records: list[dict], target: float) -> float:
    """1.0: nothing used. 0.0: the budget for failures is empty. Below 0: more than allowed."""
    # With a target of 99%, the budget is 1%. Half a percent of failures leaves half of it.
    return 1 - (1 - success_rate(records)) / (1 - target)
