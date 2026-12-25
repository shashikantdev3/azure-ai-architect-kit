"""Reference solution for Task 12.2. Try the starter first."""

PRICES = {
    "mini": {"in": 0.75, "cached": 0.075, "out": 4.50},
    "luna": {"in": 0.10, "cached": 0.01, "out": 0.50},
}


def cost(line: dict) -> float:
    if line["status"] != 200:
        return 0.0
    price = PRICES[line["model"]]
    fresh = line["in"] - line["cached"]
    usd = fresh * price["in"] + line["cached"] * price["cached"] + line["out"] * price["out"]
    return usd / 1_000_000


def bill(log: list[dict], fixed_cost: float = 0.0) -> dict[str, float]:
    own: dict[str, float] = {}
    for line in log:
        own[line["team"]] = own.get(line["team"], 0.0) + cost(line)
    total = sum(own.values())
    return {
        team: usd + fixed_cost * (usd / total if total else 1 / len(own))
        for team, usd in own.items()
    }


def status(tokens: int, used_minute: int, used_month: int, per_minute: int, per_month: int) -> int:
    if used_month + tokens > per_month:
        return 403
    if used_minute + tokens > per_minute:
        return 429
    return 200


def reserved_pays_off(usd_per_hour: float, token_bill_per_month: float) -> bool:
    return usd_per_hour * 730 < token_bill_per_month
