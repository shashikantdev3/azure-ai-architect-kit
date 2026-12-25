"""Reference solution for Task 10.3. Try the starter first."""


def is_failure(record: dict) -> bool:
    if record.get("filtered"):
        return False
    return record["status"] >= 500 or record["status"] == 429


def success_rate(records: list[dict]) -> float:
    total = sum(record["count"] for record in records)
    failed = sum(record["count"] for record in records if is_failure(record))
    return 1 - failed / total if total else 1.0


def p95(records: list[dict]) -> float:
    total, reached = sum(record["count"] for record in records), 0
    for record in sorted(records, key=lambda r: r["ms"]):
        reached += record["count"]
        if reached >= 0.95 * total:
            return record["ms"]
    return 0.0


def budget_left(records: list[dict], target: float) -> float:
    return 1 - (1 - success_rate(records)) / (1 - target)
