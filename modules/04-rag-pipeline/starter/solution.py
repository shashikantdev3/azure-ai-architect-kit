"""One possible solution for Task 04.2. Try rag_starter.py first."""

from __future__ import annotations

import re

from rag_starter import cosine


def chunk_markdown(text: str, max_chars: int = 400) -> list[dict]:
    sections: list[tuple[str, list[str]]] = []
    for line in text.splitlines():
        if line.startswith("#"):
            sections.append((line.lstrip("#").strip(), []))
        elif sections:
            sections[-1][1].append(line)
        else:
            sections.append(("", [line]))
    chunks = []
    for section, lines in sections:
        body = "\n".join(lines).strip()
        if not body:
            continue
        current = ""
        for paragraph in [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]:
            candidate = f"{current}\n\n{paragraph}" if current else paragraph
            if current and len(f"{section}\n{candidate}") > max_chars:
                chunks.append({"section": section, "text": f"{section}\n{current}"})
                current = paragraph
            else:
                current = candidate
        if current:
            chunks.append({"section": section, "text": f"{section}\n{current}"})
    return chunks


def top_k(query_vector: list[float], items: list[tuple[dict, list[float]]], k: int) -> list[dict]:
    scored = [{**chunk, "score": cosine(query_vector, vector)} for chunk, vector in items]
    scored.sort(key=lambda c: -c["score"])
    return scored[:k]


def build_prompt(question: str, chunks: list[dict]) -> list[dict]:
    system = (
        "Answer only from the numbered sources. Cite each fact as [n]. "
        "If the sources do not answer the question, say \"I don't know\"."
    )
    sources = "\n\n".join(f"[{i}] {c['text']}" for i, c in enumerate(chunks, start=1))
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": f"Sources:\n{sources}\n\nQuestion: {question}"},
    ]
