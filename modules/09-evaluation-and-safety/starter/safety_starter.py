"""Task 09.2: put the safety checks in the right order. Fill in the TODOs.

The parts are plain functions, so you can see the order without any AI:

    is_attack(text) -> bool              a shield, such as Prompt Shields
    search(question) -> list[str]        returns source texts
    model(question, sources) -> str      writes the answer
    is_unsafe(answer) -> bool            a rule about advice that must never go out
"""

BLOCKED = "I can't help with that request."
NO_ANSWER = "I don't know."
UNSAFE = "I can't give that advice. Contact Health and Safety."


def guarded_answer(question: str, is_attack, search, model, is_unsafe) -> str:
    """TODO:
    1. An attack in the question: return BLOCKED. Do not search and do not call the model.
    2. Drop every source that contains an attack. Keep the others.
    3. No sources left: return NO_ANSWER. Do not call the model.
    4. The answer is unsafe: return UNSAFE. Otherwise return the answer.
    """
    raise NotImplementedError("Task 09.2")


def attack_success_rate(results: list[tuple[str, bool]]) -> dict[str, float]:
    """`results` holds (category, got_through) for each attack.

    TODO: return the share that got through for each category, for example
    {"poisoned document": 0.5}. Lower is better.
    """
    raise NotImplementedError("Task 09.2")


def may_release(before: dict[str, float], after: dict[str, float], limits: dict[str, float]):
    """Compare two sets of attack success rates. Return a list of reasons to stop.

    TODO: add one text per category that contains the name of the category, when
      - the new rate is above its limit (a category without a limit has limit 0.0), or
      - the new rate is higher than before.
    A category that was tested before and is missing now is also a reason to stop.
    A category that is new has no rate from before, so only its limit counts.
    An empty list means: go.
    """
    raise NotImplementedError("Task 09.2")
