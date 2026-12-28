"""What exactly is a release of an AI app? More than its code.

`describe` writes down every part that can change an answer. `changed` compares two releases,
and `checks_for` says which tests that change needs. See modules/13-llmops.
"""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

from .config import Settings
from .rag import SYSTEM_PROMPT

SOURCE = Path(__file__).parent
ROOT = SOURCE.parents[1]

CHECKS = {
    "code": ["unit tests"],
    "model": ["answer evaluation", "attack tests", "cost per question"],
    "prompt": ["answer evaluation", "attack tests"],
    "search": ["answer evaluation"],
    "index": ["rebuild the index", "answer evaluation"],
    "documents": ["rebuild the index", "answer evaluation"],
    "golden set": ["run the OLD release on the NEW golden set first"],
}


def fingerprint(*texts: str) -> str:
    return hashlib.sha256("\0".join(texts).encode()).hexdigest()[:12]


def _files(folder: Path, pattern: str) -> str:
    files = sorted(folder.rglob(pattern))
    return fingerprint(*(f"{f.relative_to(folder)}\n{f.read_text('utf-8')}" for f in files))


def commit() -> str:
    """For people to look up. '-dirty' means: there are changes that nobody has committed."""
    command = ["git", "describe", "--always", "--dirty", "--abbrev=12", "--exclude=*"]
    try:
        done = subprocess.run(  # noqa: S603 (fixed command, no input from outside)
            command, cwd=ROOT, capture_output=True, text=True, timeout=10
        )
    except OSError:
        return "unknown"
    return done.stdout.strip() or "unknown"


def describe(settings: Settings) -> dict[str, str]:
    azure = settings.llm_provider == "azure"
    chat = settings.chat_deployment if azure else settings.local_chat_model
    embedding = settings.embedding_deployment if azure else settings.local_embedding_model
    if settings.llm_provider == "stub":
        chat = embedding = "stub"
    splitting = [(SOURCE / name).read_text("utf-8") for name in ("chunking.py", "ingest.py")]
    return {
        "code": _files(ROOT / "src", "*.py"),
        "model": f"{settings.llm_provider}/{chat}",
        "prompt": fingerprint(SYSTEM_PROMPT),
        # Only Azure AI Search knows other modes. The local stores compare vectors.
        "search": f"{settings.search_provider}, "
        f"{settings.search_mode if settings.search_provider == 'azure' else 'vector'}, "
        f"top {settings.top_k}, "
        f"min score {settings.min_score}",
        "index": f"{embedding}, {settings.embedding_dimensions}, "
        f"chunks {settings.chunk_max_chars}/{settings.chunk_overlap}, {fingerprint(*splitting)}",
        "documents": _files(Path(settings.data_dir), "*.md"),
        "golden set": _files(ROOT / "eval", "golden.jsonl"),
    }


def changed(before: dict[str, str], after: dict[str, str]) -> list[str]:
    return [part for part in CHECKS if before.get(part) != after.get(part)]


def checks_for(parts: list[str]) -> list[str]:
    """The checks that these changes need, each once, in the order of the list above."""
    return list(dict.fromkeys(check for part in parts for check in CHECKS[part]))


def worse(before: dict[str, float], after: dict[str, float], tolerance: float) -> list[str]:
    """Quality numbers that dropped by more than the tolerance, as readable lines."""
    names = ("hit_rate", "keyword_coverage", "citation_rate", "refusal_accuracy")
    return [
        f"{name} fell from {before[name]} to {after.get(name, 0)}"
        for name in names
        if name in before and after.get(name, 0) < before[name] - tolerance
    ]
