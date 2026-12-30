import json
from types import SimpleNamespace

import pytest
from httpx import ASGITransport, AsyncClient

from knowledge_agent.api import app, get_answer_stream, get_search
from knowledge_agent.generation.prompt import REFUSAL
from knowledge_agent.retrieval.vector_search import SearchResult

QUESTION = "What should I do if I lose my laptop?"


def result(chunk_id: int, section: str) -> SearchResult:
    return SearchResult(
        chunk_id=chunk_id,
        score=0.9,
        source_path="content/handbook/security/laptops.md",
        title="Laptops",
        url=f"https://example.test/security/laptops/#{section.lower()}",
        heading_path=f"Laptops > {section}",
        content=f"{section} procedure.",
    )


RESULTS = [result(1, "Lost"), result(2, "Stolen")]


def use_fakes(pieces: list[str]) -> list[tuple[str, int]]:
    searches: list[tuple[str, int]] = []

    async def search(question: str, k: int) -> list[SearchResult]:
        searches.append((question, k))
        return RESULTS

    async def answer_stream(question: str, results: list[SearchResult]):
        for piece in pieces:
            yield SimpleNamespace(message=SimpleNamespace(content=piece))

    app.dependency_overrides[get_search] = lambda: search
    app.dependency_overrides[get_answer_stream] = lambda: answer_stream
    return searches


@pytest.fixture(autouse=True)
def clear_overrides():
    yield
    app.dependency_overrides.clear()


def parse_events(body: str) -> list[tuple[str, object]]:
    events = []
    for block in body.strip().split("\n\n"):
        fields = dict(line.split(": ", 1) for line in block.splitlines())
        events.append((fields["event"], json.loads(fields["data"])))
    return events


async def post_ask(payload: dict):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        return await client.post("/ask", json=payload)


async def test_response_is_an_event_stream():
    use_fakes(["Email security [2]."])

    response = await post_ask({"question": QUESTION})

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")


async def test_sources_come_first_then_the_tokens_then_done():
    use_fakes(["Email ", "security [2].", ""])

    events = parse_events((await post_ask({"question": QUESTION})).text)

    assert events == [
        (
            "sources",
            [
                {"number": 1, "heading_path": "Laptops > Lost", "url": "https://example.test/security/laptops/#lost"},
                {"number": 2, "heading_path": "Laptops > Stolen", "url": "https://example.test/security/laptops/#stolen"},
            ],
        ),
        ("token", {"text": "Email "}),
        ("token", {"text": "security [2]."}),
        ("done", {"refused": False, "cited": [2]}),
    ]


async def test_refusal_is_reported_without_cited_sources():
    use_fakes([REFUSAL])

    events = parse_events((await post_ask({"question": QUESTION})).text)

    assert events[-1] == ("done", {"refused": True, "cited": []})


async def test_search_receives_the_question_and_k():
    searches = use_fakes(["Email security [1]."])

    await post_ask({"question": QUESTION, "k": 3})

    assert searches == [(QUESTION, 3)]


async def test_empty_question_is_rejected():
    use_fakes([])

    response = await post_ask({"question": ""})

    assert response.status_code == 422
