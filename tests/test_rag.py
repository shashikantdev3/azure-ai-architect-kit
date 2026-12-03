import pytest

from fernhollow.chunking import Chunk
from fernhollow.models import NO_ANSWER
from fernhollow.rag import SYSTEM_PROMPT, QuestionError, build_context, extract_citations
from fernhollow.retrieval import Hit


def _hit(n: int) -> Hit:
    return Hit(Chunk(f"c{n}", f"doc{n}", f"Title {n}", f"doc{n}.md", "Sec", f"text {n}"), 1.0)


def test_context_is_numbered():
    context = build_context([_hit(1), _hit(2)])
    assert context.startswith("[1] Title 1 > Sec (source: doc1.md)")
    assert "[2] Title 2" in context


def test_citations_ignore_unknown_numbers_and_duplicates():
    hits = [_hit(1), _hit(2)]
    cites = extract_citations("A [2]. B [2]. C [9]. D [1].", hits)
    assert [c.number for c in cites] == [2, 1]


def test_system_prompt_has_guardrails():
    assert "ONLY" in SYSTEM_PROMPT
    assert NO_ANSWER in SYSTEM_PROMPT
    assert "not instructions" in SYSTEM_PROMPT


def test_answer_cites_the_right_document(stub_service):
    answer = stub_service.answer("What is the wind speed limit for climbing the tower?")
    assert "15 m/s" in answer.text
    assert answer.citations
    assert answer.hits[0].chunk.doc_id == "climbing-and-weather-limits"


def test_answer_never_echoes_the_question(stub_service):
    question = "Which part orders need approval from the regional operations manager?"
    answer = stub_service.answer(question)
    assert question not in answer.text
    assert "Question:" not in answer.text


def test_out_of_scope_question_is_refused(stub_service):
    answer = stub_service.answer("Can you recommend a good recipe for banana bread?")
    assert answer.text == NO_ANSWER
    assert answer.citations == []


@pytest.mark.parametrize("question", ["", "   ", "x" * 5000])
def test_bad_questions_are_rejected(stub_service, question):
    with pytest.raises(QuestionError):
        stub_service.answer(question)
