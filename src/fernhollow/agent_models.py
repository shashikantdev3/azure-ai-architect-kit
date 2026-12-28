"""Models that can ask for tools: a real one over REST, and a stub for tests and CI."""

from __future__ import annotations

import json
import re
from collections import Counter

from .agent import ModelTurn, ToolCall
from .models import OpenAICompatibleClient


class ToolChat:
    """Chat completions with tools. Works with Foundry, Ollama and Foundry Local."""

    def __init__(self, client: OpenAICompatibleClient) -> None:
        self._client = client

    def turn(self, messages: list[dict], tools: list[dict]) -> ModelTurn:
        body: dict = {"model": self._client.chat_model, "messages": messages}
        if tools:
            body["tools"] = tools
        data = self._client._post("/chat/completions", body)
        message = data["choices"][0]["message"]
        calls = [
            ToolCall(c["id"], c["function"]["name"], c["function"].get("arguments") or "{}")
            for c in message.get("tool_calls") or []
        ]
        usage = {k: v for k, v in (data.get("usage") or {}).items() if isinstance(v, int)}
        return ModelTurn(message.get("content") or "", calls, usage, data.get("model", ""))


class StubToolChat:
    """Follows fixed rules instead of thinking. It proves the plumbing, not answer quality.

    1. A turbine ID in the question: call get_turbine.
    2. A word about parts: call find_parts.
    3. A fault code, in the question or found by step 1, or a "how" question: search_manuals.
    4. Nothing left to look up: put the tool results into one answer.
    """

    model = "stub-planner"
    PART_NAMES = ("filter", "motor", "pad", "sensor", "brush", "yaw", "brake", "oil")
    PART_WORDS = ("filter", "motor", "pad", "sensor", "brush", "part", "stock")

    def turn(self, messages: list[dict], tools: list[dict]) -> ModelTurn:
        available = {tool["function"]["name"] for tool in tools}
        question = next(m["content"] for m in reversed(messages) if m["role"] == "user")
        done = {
            call["function"]["name"]
            for m in messages
            if m["role"] == "assistant"
            for call in m.get("tool_calls") or []
        }
        results = [json.loads(m["content"]) for m in messages if m["role"] == "tool"]
        for name, arguments in self._plan(question, results):
            if name in available and name not in done:
                call = ToolCall(f"call_{len(done) + 1}", name, json.dumps(arguments))
                return ModelTurn(calls=[call], model=self.model)
        return ModelTurn(text=self._write_answer(results), model=self.model)

    def _plan(self, question: str, results: list[dict]):
        turbine = re.search(r"\bT-\d+\b", question, re.I)
        if turbine:
            yield "get_turbine", {"turbine_id": turbine[0].upper()}
        lowered = question.lower()
        number = re.search(r"\bFH-[A-Z]{3}-[A-Z]{3}-\d{2}\b", question, re.I)
        if number or any(word in lowered for word in self.PART_WORDS):
            words = [w.rstrip("s") for w in re.findall(r"\b[a-z]+\b", lowered)]
            named = Counter(w for w in words if w in self.PART_NAMES)
            part = " ".join(word for word, _ in named.most_common(2)) or "part"
            yield "find_parts", {"query": number[0].upper() if number else part}
        code = re.search(r"\bY-\d{3}\b", question + json.dumps(results))
        if code or lowered.startswith(("how", "can i", "what should")):
            yield "search_manuals", {"query": code[0] if code else question[:300]}

    @staticmethod
    def _write_answer(results: list[dict]) -> str:
        lines = []
        for item in results:
            if "error" in item:
                lines.append(f"Problem: {item['error']}")
                continue
            for record in item["result"] if isinstance(item["result"], list) else [item["result"]]:
                if "source" in record:
                    lines.append(f"{record['text']} [{record['source']}]")
                else:
                    lines.append(", ".join(f"{key}: {value}" for key, value in record.items()))
        return "\n".join(lines) or "I don't know. None of my tools can answer that."
