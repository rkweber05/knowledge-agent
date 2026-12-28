from types import SimpleNamespace

import pytest

from knowledge_agent.ingestion.chunker import Chunk
from knowledge_agent.ingestion.loader import SourceDocument
from knowledge_agent.ingestion.store import store_document
from knowledge_agent.retrieval.vector_search import vector_search

DIMENSIONS = 1024
DOCUMENT = SourceDocument(
    source_path="content/handbook/security/search-test.md",
    url="https://example.test/security/search-test/",
    title="Search Test",
    section="security",
    content="## Exact\n\nSame direction.\n\n## Close\n\nNearby direction.\n\n## Opposite\n\nOther way.",
)
CHUNKS = [
    Chunk(position=0, heading_path="Search Test > Opposite", content="Other way."),
    Chunk(position=1, heading_path="Search Test > Close", content="Nearby direction."),
    Chunk(position=2, heading_path="Search Test > Exact", content="Same direction."),
]


def vector(first: float, second: float) -> list[float]:
    return [first, second] + [0.0] * (DIMENSIONS - 2)


QUESTION_VECTOR = vector(1.0, 0.0)
EMBEDDINGS = [vector(-1.0, 0.0), vector(0.8, 0.6), vector(1.0, 0.0)]


class FakeClient:
    async def embed(self, model: str, input: str) -> SimpleNamespace:
        return SimpleNamespace(embeddings=[QUESTION_VECTOR])


async def test_closest_chunks_come_first_with_score_and_source(connection):
    await store_document(connection, DOCUMENT, "abc123", CHUNKS, EMBEDDINGS)

    results = await vector_search(connection, FakeClient(), "fake-model", "any question", k=2)

    assert [result.heading_path for result in results] == ["Search Test > Exact", "Search Test > Close"]
    assert [result.score for result in results] == pytest.approx([1.0, 0.8])
    assert results[0].source_path == DOCUMENT.source_path
    assert results[0].url == DOCUMENT.url
    assert results[0].title == "Search Test"
    assert results[0].content == "Same direction."


async def test_k_limits_the_number_of_results(connection):
    await store_document(connection, DOCUMENT, "abc123", CHUNKS, EMBEDDINGS)

    results = await vector_search(connection, FakeClient(), "fake-model", "any question", k=1)

    assert len(results) == 1
