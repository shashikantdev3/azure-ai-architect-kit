"""What an AI gateway does, small enough to read: count tokens per team, and say no in time.

This is a model for learning. In Azure the same job is one policy in API Management; see
labs/gateway and modules/12-ai-gateway-and-cost.
"""

from __future__ import annotations

from dataclasses import dataclass

PRICES = {  # USD for 1M tokens (input, output), Global Standard, East US, checked 2026-12-25
    "gpt-5.4-mini": (0.75, 4.50),
    "gpt-5.4-nano": (0.20, 1.25),
    "gpt-6-luna": (0.10, 0.50),
}


def cost(model: str, tokens_in: int, tokens_out: int) -> float:
    price_in, price_out = PRICES[model]
    return (tokens_in * price_in + tokens_out * price_out) / 1_000_000


class TokenBucket:
    """Holds one minute of tokens and refills all the time, so a short burst still passes."""

    def __init__(self, per_minute: int) -> None:
        self.per_minute = per_minute
        self._level, self._time = float(per_minute), 0.0

    def take(self, tokens: int, now: float) -> bool:
        refill = (now - self._time) * self.per_minute / 60
        self._level, self._time = min(self.per_minute, self._level + refill), now
        if tokens > self._level:
            return False
        self._level -= tokens
        return True


@dataclass
class Team:
    name: str
    questions_per_minute: int
    tokens_per_minute: int  # the limit the gateway sets for this team
    tokens_in: int = 2_000
    tokens_out: int = 150


@dataclass
class Result:
    team: str
    asked: int = 0
    answered: int = 0
    stopped_by_gateway: int = 0
    stopped_by_model: int = 0
    usd: float = 0.0


def simulate(
    teams: list[Team], model_tpm: int, minutes: int, limits: bool, model: str = "gpt-5.4-mini"
) -> list[Result]:
    """Teams share one model deployment. Nobody retries, so each refusal is a lost question."""
    shared = TokenBucket(model_tpm)
    own = {team.name: TokenBucket(team.tokens_per_minute) for team in teams}
    results = {team.name: Result(team.name) for team in teams}
    arrivals = sorted(
        (number * 60 / team.questions_per_minute, index)
        for index, team in enumerate(teams)
        for number in range(team.questions_per_minute * minutes)
    )
    for now, index in arrivals:
        team = teams[index]
        result, tokens = results[team.name], team.tokens_in + team.tokens_out
        result.asked += 1
        if limits and not own[team.name].take(tokens, now):
            result.stopped_by_gateway += 1
        elif not shared.take(tokens, now):
            result.stopped_by_model += 1
        else:
            result.answered += 1
            result.usd += cost(model, team.tokens_in, team.tokens_out)
    return list(results.values())
