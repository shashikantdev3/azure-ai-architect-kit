"""Task 14.2: four small functions behind "the data is right". Fill in the TODOs."""

import re  # noqa: F401


def plan(source: dict[str, str], ledger: dict[str, str]) -> dict[str, list[str]]:
    """TODO: compare the source with what the index holds.

    Both map a document name to its fingerprint. Return three sorted lists:
        {"new": [...], "changed": [...], "deleted": [...]}
    """
    raise NotImplementedError("Task 14.2")


def redact(text: str) -> str:
    """TODO: replace every email address by [email] and every phone number by [phone].

    A phone number here is a "+" followed by 8 to 15 digits, with single spaces or hyphens
    allowed between the digits. Nothing else may change: "T-07", "15 m/s" and "2,000 EUR" stay.
    """
    raise NotImplementedError("Task 14.2")


def biggest_share(records: list[dict], key: str) -> float:
    """TODO: how uneven is a partition key?

    Return the share of the records that have the most common value of `key`: 0.5 means that
    half of all records land in one partition. An empty list gives 0.0.
    """
    raise NotImplementedError("Task 14.2")


def expired(records: list[dict], now: int, keep_days: int) -> list[str]:
    """TODO: the ids of the records that are older than `keep_days`.

    A record: {"id": "m1", "created": 1700000000, "legal_hold": False}. Times are in seconds.
    Exactly `keep_days` old is not expired yet. A record with a legal hold never expires.
    """
    raise NotImplementedError("Task 14.2")
