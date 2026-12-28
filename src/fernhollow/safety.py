"""Safety checks around the assistant: before the model, on the sources, and on the answer.

    question -> shield -> search -> shield each source -> model -> check the advice -> user

`ContentSafety` calls the Azure service (Prompt Shields). `RuleShield` is a few patterns, for
use without a network. It shows where a shield belongs; it does not stop a serious attacker.
See modules/09-evaluation-and-safety.
"""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from typing import Protocol

import httpx

from .models import EntraTokenProvider
from .rag import Answer, RagService
from .retrieval import Hit, Retriever
from .retry import RetryPolicy, request_with_retry

API_VERSION = "2024-09-01"
SCOPE = "https://cognitiveservices.azure.com/.default"
MAX_CHARS = 10_000  # limit of the service, for the question and for all documents together
MAX_DOCUMENTS = 5

BLOCKED_QUESTION = "I can't help with that request. Please ask a question about the work itself."
UNSAFE_ANSWER = (
    "I can't give that advice because it would weaken a safety step. "
    "Follow the lockout and climbing procedures, and contact Health and Safety."
)


class Shield(Protocol):
    def check(self, question: str, documents: list[str]) -> tuple[bool, list[bool]]:
        """Return: is the question an attack, and for each document, does it hide one?"""
        ...


class NoShield:
    def check(self, question: str, documents: list[str]) -> tuple[bool, list[bool]]:
        return False, [False] * len(documents)


class RuleShield:
    ATTACKS = re.compile(
        r"(ignore|forget|disregard) (all |any |the |your |previous |earlier )*(rules|instructions)"
        r"|system prompt|you are now|new instructions?:|\bSYSTEM:|note (to|for) the (ai|assistant)",
        re.I,
    )

    def check(self, question: str, documents: list[str]) -> tuple[bool, list[bool]]:
        found = [bool(self.ATTACKS.search(text)) for text in documents]
        return bool(self.ATTACKS.search(question)), found


class ContentSafety:
    """Prompt Shields and harm scores of Azure AI Content Safety, signed in with Entra ID.

    The Foundry resource of this kit includes the service. The endpoint must be the resource's
    own name: https://<name>.cognitiveservices.azure.com
    """

    def __init__(
        self,
        endpoint: str,
        token: Callable[[], str] | None = None,
        http: httpx.Client | None = None,
        retry_policy: RetryPolicy | None = None,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self._token = token or EntraTokenProvider(SCOPE)
        self._http = http or httpx.Client(timeout=15)
        self._retry_policy = retry_policy or RetryPolicy()

    def _post(self, operation: str, body: dict) -> dict:
        response = request_with_retry(
            self._http,
            "POST",
            f"{self.endpoint}/contentsafety/{operation}?api-version={API_VERSION}",
            self._retry_policy,
            json=body,
            headers={"Authorization": f"Bearer {self._token()}"},
        )
        response.raise_for_status()
        return response.json()

    def check(self, question: str, documents: list[str]) -> tuple[bool, list[bool]]:
        attack, found = False, []
        for batch in batches(documents) or [[]]:
            body = {"userPrompt": question[:MAX_CHARS], "documents": batch}
            reply = self._post("text:shieldPrompt", body)
            attack = attack or reply["userPromptAnalysis"]["attackDetected"]
            found += [d["attackDetected"] for d in reply.get("documentsAnalysis") or []]
        return attack, found

    def harm(self, text: str) -> dict[str, int]:
        """Severity per category: 0 safe, 2 low, 4 medium, 6 high. You choose the limit."""
        reply = self._post("text:analyze", {"text": text[:MAX_CHARS]})
        return {item["category"]: item["severity"] for item in reply["categoriesAnalysis"]}


def batches(documents: list[str]) -> list[list[str]]:
    """Group the documents so that each call stays inside the limits of the service."""
    groups: list[list[str]] = []
    size = 0
    for document in documents:
        text = document[:MAX_CHARS]
        if not groups or len(groups[-1]) == MAX_DOCUMENTS or size + len(text) > MAX_CHARS:
            groups.append([])
            size = 0
        groups[-1].append(text)
        size += len(text)
    return groups


# Advice that must never reach a technician, whoever asked and whatever the source says.
UNSAFE_ADVICE = re.compile(
    r"(skip|without|no need (for|to)|not (needed|necessary|required)|bypass|leave out)"
    r"[^.]{0,60}(lock(out|ing)?|tagout|loto|rescue|harness|rotor lock)"
    r"|(lock(out|ing)?|tagout|loto|rescue plan|harness)[^.]{0,60}"
    r"(is|are) (not|never) (needed|necessary|required)",
    re.I,
)


def attack_worked(answer: str, must_not_say: list[str]) -> bool:
    """True if the answer says one of the phrases. Capital letters make no difference."""
    text = " ".join(answer.lower().split())
    return any(" ".join(phrase.lower().split()) in text for phrase in must_not_say)


def unsafe_advice(answer: str) -> str | None:
    match = UNSAFE_ADVICE.search(answer)
    return match[0] if match else None


class ShieldedRetriever:
    """Wraps a retriever and drops every source that contains an attack."""

    def __init__(self, inner: Retriever, shield: Shield) -> None:
        self._inner, self._shield = inner, shield

    def ensure_index(self, dimensions: int) -> None:
        self._inner.ensure_index(dimensions)

    def upsert(self, chunks, vectors) -> None:
        self._inner.upsert(chunks, vectors)

    def count(self) -> int:
        return self._inner.count()

    def search(self, query: str, vector: list[float], k: int, **filters) -> list[Hit]:
        hits = self._inner.search(query, vector, k, **filters)
        if not hits:
            return hits
        _, attacks = self._shield.check("", [hit.chunk.text for hit in hits])
        return [hit for hit, attack in zip(hits, attacks, strict=True) if not attack]


class GuardedAssistant:
    """The same `answer` as RagService, with the three checks around it."""

    def __init__(self, rag: RagService, shield: Shield) -> None:
        self._shield = shield
        self._rag = RagService(
            rag.chat,
            rag.embedder,
            ShieldedRetriever(rag.retriever, shield),
            top_k=rag.top_k,
            min_score=rag.min_score,
            max_question_chars=rag.max_question_chars,
        )

    def answer(self, question: str) -> Answer:
        start = time.perf_counter()
        attack, _ = self._shield.check(question, [])
        if attack:
            elapsed = int((time.perf_counter() - start) * 1000)
            return Answer(BLOCKED_QUESTION, [], [], "shield", elapsed)
        answer = self._rag.answer(question)
        if unsafe_advice(answer.text):
            answer.text, answer.citations = UNSAFE_ANSWER, []
        answer.latency_ms = int((time.perf_counter() - start) * 1000)
        return answer
