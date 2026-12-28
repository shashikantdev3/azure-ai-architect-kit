"""The local gateway model, the lab's client, and the lab's policy file."""

import importlib.util
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from xml.etree import ElementTree

import pytest

from fernhollow.gateway import Team, TokenBucket, cost, simulate

LAB = Path(__file__).resolve().parents[1] / "labs" / "gateway"


def test_cost_of_one_question():
    assert cost("gpt-5.4-mini", 2_000, 150) == pytest.approx(0.002175)


def test_a_bucket_allows_a_burst_and_refills_over_time():
    bucket = TokenBucket(600)
    assert bucket.take(600, now=0)
    assert not bucket.take(1, now=0)
    assert bucket.take(100, now=10), "10 seconds refill 100 tokens"
    assert not bucket.take(601, now=600), "it never holds more than one minute"


def test_limits_protect_the_quiet_team_from_the_loud_one():
    teams = [Team("quiet", 5, 12_000), Team("loud", 60, 12_000)]
    before = {r.team: r for r in simulate(teams, 30_000, 30, limits=False)}
    after = {r.team: r for r in simulate(teams, 30_000, 30, limits=True)}
    assert before["quiet"].answered < before["quiet"].asked / 2
    assert after["quiet"].answered == after["quiet"].asked
    assert after["loud"].stopped_by_gateway > 0
    assert after["loud"].stopped_by_model == 0
    for r in [*before.values(), *after.values()]:
        assert r.asked == r.answered + r.stopped_by_gateway + r.stopped_by_model


def test_the_lab_policy_is_valid_and_never_forwards_the_team_key():
    text = (LAB / "infra" / "policy.xml").read_text(encoding="utf-8")
    inbound = ElementTree.fromstring(text).find("inbound")
    order = [step.tag for step in inbound]
    assert order.index("llm-token-limit") < order.index("authentication-managed-identity")
    key = inbound.find("set-header[@name='team-key']")
    assert key.get("exists-action") == "delete"
    assert set(re.findall(r"__\w+__", text)) == {"__TPM__", "__AUDIENCE__"}


def test_the_lab_client_stops_at_the_limit(capsys, monkeypatch):
    seen = []

    class Gateway(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append((self.path, self.headers["team-key"], body["model"]))
            limited = len(seen) == 3
            reply = {"usage": {"total_tokens": 200}} if not limited else {"message": "limit"}
            self.send_response(429 if limited else 200)
            self.send_header("Retry-After" if limited else "x-remaining-tokens", "30")
            self.end_headers()
            self.wfile.write(json.dumps(reply).encode())

        def log_message(self, *_):
            pass

    server = HTTPServer(("127.0.0.1", 0), Gateway)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    spec = importlib.util.spec_from_file_location("ask", LAB / "ask.py")
    ask = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ask)
    monkeypatch.setenv("GATEWAY_KEY", "test-value")
    try:
        ask.main(f"http://127.0.0.1:{server.server_port}/openai/v1", questions=10)
    finally:
        server.shutdown()
        server.server_close()
    printed = capsys.readouterr().out
    assert seen[0] == ("/openai/v1/chat/completions", "test-value", "chat")
    assert len(seen) == 3
    assert "429" in printed and "test-value" not in printed
