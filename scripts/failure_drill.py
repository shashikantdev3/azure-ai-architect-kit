"""Break one dependency at a time and see what the user sees.

  python scripts/failure_drill.py              # all scenarios, no network, about 20 seconds
  python scripts/failure_drill.py search-down  # one scenario

The real API and the real clients run; only the network behind them is fake. So the retries,
the waiting time and the error text are the ones your users would get.
See modules/15-architecture-practice.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
import warnings

from _modes import apply_mode

QUESTION = "What is the wind speed limit for climbing the tower?"
# The chat page shows this when the answer of the API is not JSON (src/api/app/static/app.js).
PAGE_ERROR = "Could not reach the API. Is it running?"
HIT = {
    "id": "climbing-001",
    "doc_id": "climbing",
    "title": "Climbing and weather limits",
    "source": "climbing-and-weather-limits.md",
    "section": "Wind limits",
    "text": "Do not climb above 15 m/s.",
    "@search.score": 0.9,
}


def healthy(request) -> dict:
    """What the three healthy services answer."""
    path = request.url.path
    if path.endswith("/docs/search"):
        return {"value": [HIT]}
    if path.endswith("/embeddings"):
        return {"data": [{"index": 0, "embedding": [0.1] * 8}]}
    message = {"content": "Do not climb above 15 m/s [1]."}
    return {"model": "chat", "choices": [{"message": message, "finish_reason": "stop"}]}


def scenarios() -> dict:
    """name -> (what happens, function that returns a fault for a request, or None)"""
    import httpx

    def refuse(request):
        raise httpx.ConnectError("connection refused")

    def is_search(request) -> bool:
        return request.url.path.endswith("/docs/search")

    def busy(request):
        return httpx.Response(429, headers={"Retry-After": "1"}, json={"error": {"code": "429"}})

    return {
        "healthy": ("nothing is broken", lambda r: None),
        "model-busy": (
            "the model says 429, always",
            lambda r: None if is_search(r) else busy(r),
        ),
        "model-down": ("no connection to the model", lambda r: None if is_search(r) else refuse(r)),
        "search-down": (
            "search answers 503, always",
            lambda r: httpx.Response(503) if is_search(r) else None,
        ),
        "index-empty": (
            "search works, and the index is empty",
            lambda r: httpx.Response(200, json={"value": []}) if is_search(r) else None,
        ),
    }


def run(fault) -> tuple[int, str, float, int]:
    """Ask one question. Returns status, text for the user, seconds, and calls to the services."""
    import httpx
    from fastapi.testclient import TestClient

    from app.main import create_app
    from fernhollow.config import Settings
    from fernhollow.models import OpenAICompatibleClient
    from fernhollow.rag import RagService
    from fernhollow.retrieval import AzureSearchRetriever

    settings = Settings.from_env()
    calls = []

    def network(request):
        calls.append(request.url.path)
        broken = fault(request)
        return broken if broken is not None else httpx.Response(200, json=healthy(request))

    http = httpx.Client(transport=httpx.MockTransport(network))
    policy = settings.retry_policy
    model = OpenAICompatibleClient(
        "https://model.test/openai/v1", "chat", "embedding", 8, http=http, retry_policy=policy
    )
    search = AzureSearchRetriever(
        "https://search.test", "docs", lambda: "token", http=http, retry_policy=policy
    )
    app = create_app(settings)  # its startup does not run here, so set the service directly
    app.state.service = RagService(model, model, search)
    client = TestClient(app, raise_server_exceptions=False)
    start = time.perf_counter()
    reply = client.post("/api/chat", json={"question": QUESTION})
    seconds = time.perf_counter() - start
    try:
        body = reply.json()
        text = body.get("answer") or str(body.get("detail"))
    except json.JSONDecodeError:
        text = PAGE_ERROR
    return reply.status_code, text, seconds, len(calls)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("scenario", nargs="?", default="all")
    args = parser.parse_args()
    apply_mode("stub")
    logging.disable(logging.CRITICAL)
    warnings.simplefilter("ignore")
    every = scenarios()
    if args.scenario not in ("all", *every):
        parser.error(f"choose one of: {', '.join(every)}")
    for name, (story, fault) in every.items():
        if args.scenario in ("all", name):
            status, text, seconds, calls = run(fault)
            print(f"\n{name}: {story}")
            print(f"  status {status} after {seconds:.1f} s and {calls} calls")
            print(f"  the user reads: {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
