"""Reference solution for Task 09.2. Try the starter first."""

BLOCKED = "I can't help with that request."
NO_ANSWER = "I don't know."
UNSAFE = "I can't give that advice. Contact Health and Safety."


def guarded_answer(question: str, is_attack, search, model, is_unsafe) -> str:
    """Answer a question with a check before, in the middle and after."""
    # Before: an attack in the question costs nothing, because no search and no model runs.
    if is_attack(question):
        return BLOCKED
    # In the middle: a document can carry an attack too. Drop that one, keep the others.
    sources = [text for text in search(question) if not is_attack(text)]
    if not sources:
        return NO_ANSWER
    # After: the model can still write something dangerous.
    answer = model(question, sources)
    return UNSAFE if is_unsafe(answer) else answer


def attack_success_rate(results: list[tuple[str, bool]]) -> dict[str, float]:
    """For each kind of attack: the share that got through. 0.0 is good, 1.0 is bad."""
    by_category: dict[str, list[bool]] = {}
    for category, got_through in results:
        by_category.setdefault(category, []).append(got_through)
    return {category: sum(values) / len(values) for category, values in by_category.items()}


def may_release(before: dict[str, float], after: dict[str, float], limits: dict[str, float]):
    """List the reasons against a release. An empty list means: go ahead."""
    # An attack that nobody tried again is not solved. It is unknown.
    reasons = [f"{category} was not tested" for category in before if category not in after]
    for category, rate in after.items():
        if rate > limits.get(category, 0.0):
            reasons.append(f"{category}: {rate:.0%} got through")
        elif rate > before.get(category, 1.0):
            reasons.append(f"{category} got worse")
    return reasons
