"""Reference solution for Task 15.3. Try the starter first."""

import math


def in_a_row(parts: list[float]) -> float:
    return math.prod(parts)


def minutes_down(availability: float, days: int = 30) -> float:
    return (1 - availability) * days * 24 * 60


def two_regions(region: float, front_door: float) -> float:
    return in_a_row([1 - (1 - region) ** 2, front_door])


def tokens_per_minute(users: int, questions: float, tokens: int, busy_hour: float) -> float:
    return users * questions * tokens * busy_hour / 60
