"""Ask the gateway until it says no.

  python labs/gateway/ask.py <GATEWAY_URL>

The key of your team comes from the environment variable GATEWAY_KEY. It is never printed.
"""

import os
import sys

import httpx


def ask(url: str, key: str) -> tuple[int, dict, dict]:
    body = {
        "model": "chat",
        "messages": [{"role": "user", "content": "Explain in 80 words what a wind turbine does."}],
        "max_completion_tokens": 200,
    }
    reply = httpx.post(
        f"{url.rstrip('/')}/chat/completions", json=body, headers={"team-key": key}, timeout=60
    )
    try:
        return reply.status_code, dict(reply.headers), reply.json()
    except ValueError:
        return reply.status_code, dict(reply.headers), {"message": reply.text[:300]}


def main(url: str, questions: int = 10) -> int:
    key = os.environ.get("GATEWAY_KEY")
    if not key:
        print("Set GATEWAY_KEY first (portal: API Management, Subscriptions, team-a, Show keys).")
        return 1
    for number in range(1, questions + 1):
        status, headers, body = ask(url, key)
        if status == 200:
            used, left = body["usage"]["total_tokens"], headers.get("x-remaining-tokens", "?")
            print(f"{number:>2}  200  used {used} tokens, {left} left in this minute")
            continue
        wait = headers.get("retry-after", "?")
        print(f"{number:>2}  {status}  {body.get('message', '')[:120]}  (retry after {wait} s)")
        break
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else print(__doc__) or 1)
