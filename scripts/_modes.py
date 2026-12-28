"""Shared setup for run_local.py and run_eval.py: turn a mode into environment variables.

Order of precedence (first wins):
1. variables already set in your shell
2. your .env file in the repo root (bring your own endpoints, see .env.example)
3. values from the current azd environment (modes free, payg; after 'azd provision')
4. the mode's defaults below

Mode `env` uses only 1 and 2: you choose every provider yourself in .env.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for extra in (ROOT / "src", ROOT / "src" / "api", ROOT / "scripts" / "hooks"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

PACKAGES_MISSING = """Python cannot find the kit's packages. Is the environment switched on?
Windows: .venv\\Scripts\\activate      Mac, Linux: source .venv/bin/activate
Still missing? Run python scripts/start.py once. It installs them."""
if importlib.util.find_spec("httpx") is None:
    sys.exit(PACKAGES_MISSING)

MODES: dict[str, dict[str, str]] = {
    "stub": {"LLM_PROVIDER": "stub", "SEARCH_PROVIDER": "memory", "MIN_RETRIEVAL_SCORE": "0.2"},
    "local": {
        "LLM_PROVIDER": "openai_compatible",
        "SEARCH_PROVIDER": "qdrant",
        "INGEST_ON_STARTUP": "true",
    },
    "free": {
        "LLM_PROVIDER": "openai_compatible",
        "SEARCH_PROVIDER": "azure",
        "EMBEDDING_DIMENSIONS": "768",
        "INGEST_ON_STARTUP": "true",
    },
    "payg": {"LLM_PROVIDER": "azure", "SEARCH_PROVIDER": "azure"},
    "env": {},
}
AZD_PREFIXES = ("AZURE_", "APPLICATIONINSIGHTS_", "EMBEDDING_DIMENSIONS", "CHUNK_")


def apply_mode(mode: str) -> list[str]:
    """Set environment variables for a mode. Returns the keys loaded from .env."""
    from fernhollow.config import load_env_file

    if mode not in MODES:
        raise ValueError(f"mode must be one of {sorted(MODES)}")
    from_dotenv = load_env_file(ROOT / ".env")
    if mode in ("free", "payg"):
        from _azd import env_values

        for key, value in env_values().items():
            # In free mode embeddings come from the local model, not the Azure default size.
            if mode == "free" and key == "EMBEDDING_DIMENSIONS":
                continue
            if key.startswith(AZD_PREFIXES):
                os.environ.setdefault(key, value)
    for key, value in MODES[mode].items():
        os.environ.setdefault(key, value)
    os.environ.setdefault("DEPLOYMENT_PROFILE", mode)
    os.environ.setdefault("DATA_DIR", str(ROOT / "data" / "docs"))
    return from_dotenv


def load_documents(settings, rag) -> None:
    """Fill the in-memory index. Qdrant and Azure AI Search keep their documents themselves."""
    from fernhollow.ingest import ingest

    if settings.search_provider == "memory":
        ingest(
            settings.data_dir,
            rag.embedder,
            rag.retriever,
            chunk_max_chars=settings.chunk_max_chars,
            chunk_overlap=settings.chunk_overlap,
        )
