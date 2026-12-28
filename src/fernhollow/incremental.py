"""Keep an index equal to its source: add, replace and also delete.

`ingest` loads everything, every time, and never deletes. That is fine for nine documents.
`sync` keeps a ledger, a small file that says what is in the index, and does only what is
needed. See modules/14-data-for-ai.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .chunking import (
    DEFAULT_MAX_CHARS,
    DEFAULT_OVERLAP,
    Document,
    chunk_document,
    load_folder,
)
from .models import Embedder
from .release import fingerprint
from .retrieval import AzureSearchRetriever, InMemoryRetriever, QdrantRetriever, Retriever


@dataclass
class Plan:
    new: list[Document]
    changed: list[Document]
    deleted: list[str]  # doc ids
    unchanged: int


class Ledger:
    """What the index holds: for each document its fingerprint and the ids of its chunks.

    `recipe` describes how chunks and vectors are made (embedding model, chunk size). With
    another recipe the old vectors are useless, so every document counts as changed.
    """

    def __init__(self, path: Path, recipe: str) -> None:
        self.path, self.recipe = path, recipe
        data = json.loads(path.read_text("utf-8")) if path.is_file() else {}
        self.documents: dict[str, dict] = data.get("documents", {})
        if data.get("recipe") != recipe:
            for entry in self.documents.values():
                entry["fingerprint"] = ""

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {"recipe": self.recipe, "documents": self.documents}
        self.path.write_text(json.dumps(data, indent=1), encoding="utf-8")


def forget_if_empty(ledger: Ledger, retriever: Retriever) -> None:
    """An empty index beats the ledger: somebody deleted the index, so load everything again."""
    if ledger.documents and retriever.count() == 0:
        ledger.documents = {}


def make_plan(documents: list[Document], ledger: Ledger) -> Plan:
    known = ledger.documents
    new = [d for d in documents if d.doc_id not in known]
    changed = [
        d
        for d in documents
        if d.doc_id in known and known[d.doc_id]["fingerprint"] != fingerprint(d.text)
    ]
    deleted = sorted(set(known) - {d.doc_id for d in documents})
    return Plan(new, changed, deleted, len(documents) - len(new) - len(changed))


def delete_chunks(retriever: Retriever, ids: list[str]) -> None:
    if not ids:
        return
    if isinstance(retriever, InMemoryRetriever):
        retriever._items = [(c, v) for c, v in retriever._items if c.id not in ids]
    elif isinstance(retriever, AzureSearchRetriever):
        actions = [{"@search.action": "delete", "id": chunk_id} for chunk_id in ids]
        url = retriever._url(f"/indexes/{retriever.index}/docs/index")
        body = {"value": actions}
        retriever._request("POST", url, json=body, headers=retriever._headers()).raise_for_status()
    elif isinstance(retriever, QdrantRetriever):
        url = f"{retriever.url}/collections/{retriever.collection}/points/delete?wait=true"
        body = {"filter": {"must": [{"key": "id", "match": {"any": ids}}]}}
        retriever._request("POST", url, json=body).raise_for_status()
    else:
        raise TypeError(f"no delete for {type(retriever).__name__}")


def sync(
    source: str | Path,
    embedder: Embedder,
    retriever: Retriever,
    ledger: Ledger,
    allow_mass_delete: bool = False,
    *,
    chunk_max_chars: int = DEFAULT_MAX_CHARS,
    chunk_overlap: int = DEFAULT_OVERLAP,
) -> tuple[Plan, int]:
    """Make the index equal to the folder. Returns the plan and the number of embedded chunks."""
    forget_if_empty(ledger, retriever)
    plan = make_plan(load_folder(source), ledger)
    if len(plan.deleted) > len(ledger.documents) / 2 and not allow_mass_delete:
        raise RuntimeError(
            f"{len(plan.deleted)} of {len(ledger.documents)} documents are gone from the source. "
            "Is the folder right? Nothing was changed."
        )
    retriever.ensure_index(embedder.dimensions)
    embedded = 0
    for document in plan.new + plan.changed:
        chunks = chunk_document(document, chunk_max_chars, chunk_overlap)
        for start in range(0, len(chunks), 16):
            batch = chunks[start : start + 16]
            retriever.upsert(batch, embedder.embed([c.text for c in batch]))
        embedded += len(chunks)
        ids = [c.id for c in chunks]
        before = ledger.documents.get(document.doc_id, {}).get("chunks", [])
        # A shorter version has fewer chunks. The extra old ones must go, or they stay forever.
        delete_chunks(retriever, [i for i in before if i not in ids])
        ledger.documents[document.doc_id] = {
            "fingerprint": fingerprint(document.text),
            "chunks": ids,
        }
        ledger.save()  # after each document: a crash repeats one document and loses none
    for doc_id in plan.deleted:
        delete_chunks(retriever, ledger.documents[doc_id]["chunks"])
        del ledger.documents[doc_id]
    ledger.save()
    return plan, embedded
