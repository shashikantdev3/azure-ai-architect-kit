"""Reference solution for Task 13.3. Try the starter first."""


def subject(repo: str, environment: str, owner_id: int | None = None, repo_id: int | None = None):
    if owner_id and repo_id:
        owner, name = repo.split("/")
        repo = f"{owner}@{owner_id}/{name}@{repo_id}"
    return f"repo:{repo}:environment:{environment}"


def trusts(credential: dict, token: dict) -> bool:
    pairs = (("issuer", "iss"), ("subject", "sub"), ("audience", "aud"))
    return all(credential.get(c) and credential.get(c) == token.get(t) for c, t in pairs)


STEPS = [0, 10, 50, 100]


def next_step(now: int, requests: int, errors: int, old_error_rate: float) -> int:
    if now == 0:
        return STEPS[1]
    if requests < 100:
        return now
    if errors / requests > old_error_rate + 0.01:
        return 0
    return next((step for step in STEPS if step > now), 100)
