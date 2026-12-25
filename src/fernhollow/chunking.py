"""Split Markdown documents into chunks for retrieval.

Strategy (simple on purpose, and a good place for a challenge):
1. Split on Markdown headings, so a chunk never mixes two sections.
2. If a section is too long, split it on paragraphs, and keep a small overlap.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.M)
DEFAULT_MAX_CHARS = 1200
DEFAULT_OVERLAP = 150


@dataclass(frozen=True)
class Document:
    doc_id: str
    title: str
    source: str
    text: str


@dataclass(frozen=True)
class Chunk:
    id: str
    doc_id: str
    title: str
    source: str
    section: str
    text: str


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def load_markdown(path: Path, root: Path | None = None) -> Document:
    text = path.read_text(encoding="utf-8")
    match = HEADING.search(text)
    title = match.group(2) if match else path.stem
    source = path.relative_to(root).as_posix() if root else path.name
    return Document(doc_id=slug(path.stem), title=title, source=source, text=text)


def load_folder(folder: str | Path) -> list[Document]:
    root = Path(folder)
    if not root.is_dir():
        raise FileNotFoundError(f"Data folder not found: {root.resolve()}")
    return [load_markdown(p, root) for p in sorted(root.glob("**/*.md"))]


def _sections(text: str) -> list[tuple[str, str]]:
    """Return (section heading, section text) pairs."""
    matches = list(HEADING.finditer(text))
    if not matches:
        return [("", text.strip())]
    sections: list[tuple[str, str]] = []
    preamble = text[: matches[0].start()].strip()
    if preamble:
        sections.append(("", preamble))
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[match.end() : end].strip()
        if body:
            sections.append((match.group(2), body))
    return sections


def _split_long(body: str, max_chars: int, overlap: int) -> list[str]:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    pieces: list[str] = []
    current = ""
    for paragraph in paragraphs:
        if current and len(current) + len(paragraph) + 2 > max_chars:
            pieces.append(current)
            tail = current[-overlap:] if overlap else ""
            current = f"{tail}\n\n{paragraph}" if tail else paragraph
        else:
            current = f"{current}\n\n{paragraph}" if current else paragraph
    if current:
        pieces.append(current)
    return pieces


def chunk_document(
    doc: Document, max_chars: int = DEFAULT_MAX_CHARS, overlap: int = DEFAULT_OVERLAP
) -> list[Chunk]:
    if max_chars <= 0 or overlap < 0 or overlap >= max_chars:
        raise ValueError("chunk size must be positive and overlap must be in [0, chunk size)")
    chunks: list[Chunk] = []
    for section, body in _sections(doc.text):
        for piece in _split_long(body, max_chars, overlap):
            text = f"{section}\n{piece}" if section else piece
            chunks.append(
                Chunk(
                    id=f"{doc.doc_id}-{len(chunks):03d}",
                    doc_id=doc.doc_id,
                    title=doc.title,
                    source=doc.source,
                    section=section,
                    text=text,
                )
            )
    return chunks
