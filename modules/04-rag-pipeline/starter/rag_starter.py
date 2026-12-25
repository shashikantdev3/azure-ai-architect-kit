"""Task 04.2: build the three core pieces of a RAG pipeline yourself.

Fill in the TODOs, then run:  pytest modules/04-rag-pipeline/starter -x
Stuck? Compare with solution.py in this folder, or with src/fernhollow/.
"""

from __future__ import annotations

import math


def chunk_markdown(text: str, max_chars: int = 400) -> list[dict]:
    r"""Split a Markdown document into chunks.

    Rules:
    - Start a new chunk at every line that starts with '#' (a heading).
    - Each chunk is a dict: {"section": <heading>, "text": <heading, new line, body>}.
      In both, the heading is without the # signs: "When to change", not "## When to change".
    - If a section is longer than max_chars, split it on blank lines (paragraphs) so that
      no chunk is longer than max_chars (a single paragraph longer than max_chars may stay whole).
    - Skip sections with no body text.

    Example: "# Oil\n\nEvery 30 months." gives
        [{"section": "Oil", "text": "Oil\nEvery 30 months."}]

    One way to do it:
      1. Go through text.splitlines(). A line with "#" opens a new section: remember its heading,
         line.lstrip("#").strip(), and an empty list. Every other line goes into that list.
         Text before the first heading? Open a section with the empty heading "" for it.
      2. For each section, join the lines with "\n" and use strip(). Nothing left? Skip it.
      3. Heading and body together are short enough? Then this is one chunk.
      4. Too long? Take the paragraphs, body.split("\n\n"), one after the other. Add a paragraph
         to the chunk while it fits. If it does not fit, begin a new chunk with the same heading.
    """
    # TODO: implement
    raise NotImplementedError


def cosine(a: list[float], b: list[float]) -> float:
    """Cosine similarity. Given, so you can use it in top_k."""
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


def top_k(query_vector: list[float], items: list[tuple[dict, list[float]]], k: int) -> list[dict]:
    """Return the k chunks whose vectors are most similar to the query, best first.

    items is a list of (chunk, vector) pairs. Add a "score" key to each returned chunk:
    {**chunk, "score": 0.9} is a copy of the chunk with one more key.
    """
    # TODO: implement
    raise NotImplementedError


def build_prompt(question: str, chunks: list[dict]) -> list[dict]:
    r"""Build the chat messages.

    - A system message that says: answer only from the sources, cite them as [n],
      and say "I don't know" if the sources do not answer the question.
    - A user message that lists the chunks numbered [1], [2], ... followed by the question.

    Example: [{"role": "system", "content": "Answer only from ..."},
              {"role": "user", "content": "[1] Every 30 months.\n\nHow often?"}]
    """
    # TODO: implement
    raise NotImplementedError
