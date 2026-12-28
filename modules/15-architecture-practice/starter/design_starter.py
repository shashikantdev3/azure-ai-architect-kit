"""Task 15.3: four numbers behind a design. Fill in the TODOs.

Availabilities are fractions: 99.9% is 0.999.
"""


def in_a_row(parts: list[float]) -> float:
    """TODO: the availability of a system that needs ALL parts at the same time.

    The parts multiply. An empty list gives 1.0.
    """
    raise NotImplementedError("Task 15.3")


def minutes_down(availability: float, days: int = 30) -> float:
    """TODO: how many minutes the system may be down in this many days."""
    raise NotImplementedError("Task 15.3")


def two_regions(region: float, front_door: float) -> float:
    """TODO: two equal regions behind one front door.

    The regions are down together only if both are down: (1 - region) * (1 - region).
    The front door is in a row with this pair.
    """
    raise NotImplementedError("Task 15.3")


def tokens_per_minute(users: int, questions: float, tokens: int, busy_hour: float) -> float:
    """TODO: the average load per minute in the busiest hour.

    `questions` is per user and day, `tokens` is per question, and `busy_hour` is the share of
    the day's questions that arrive in the busiest hour (0.2 means 20%).
    """
    raise NotImplementedError("Task 15.3")
