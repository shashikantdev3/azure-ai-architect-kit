"""Task 12.2: who used what, what does it cost, and when does a cheaper way pay off?

Fill in the TODOs. A log line of the gateway is a dict:

    {"team": "office", "model": "mini", "in": 2000, "cached": 0, "out": 150, "status": 200}

PRICES are USD for 1,000,000 tokens. "cached" tokens are part of "in" and cost less.
"""

PRICES = {
    "mini": {"in": 0.75, "cached": 0.075, "out": 4.50},
    "luna": {"in": 0.10, "cached": 0.01, "out": 0.50},
}


def cost(line: dict) -> float:
    """TODO: USD for one call. A refused call (status is not 200) costs nothing."""
    raise NotImplementedError("Task 12.2")


def bill(log: list[dict], fixed_cost: float = 0.0) -> dict[str, float]:
    """TODO: USD for each team: its own calls plus its share of the fixed cost.

    Share the fixed cost (gateway, search, logs) in proportion to what each team's calls cost.
    If no call cost anything, share it equally between the teams in the log.

    Example: the calls of team a cost 1 USD, those of team b 3 USD, and the fixed cost is 100 USD.
    Team a pays 1 + 25, and team b pays 3 + 75.
    """
    raise NotImplementedError("Task 12.2")


def status(tokens: int, used_minute: int, used_month: int, per_minute: int, per_month: int) -> int:
    """TODO: the answer of the gateway for a call that needs `tokens`.

    403 if the month's quota would be exceeded, otherwise 429 if the minute's limit would be
    exceeded, otherwise 200. Reaching a limit exactly is still allowed.
    """
    raise NotImplementedError("Task 12.2")


def reserved_pays_off(usd_per_hour: float, token_bill_per_month: float) -> bool:
    """TODO: reserved capacity runs 730 hours a month, used or not.

    token_bill_per_month is what you pay today, in USD, when you pay for each token.
    Return True if the reserved capacity is cheaper.
    """
    raise NotImplementedError("Task 12.2")
