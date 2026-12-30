from types import SimpleNamespace

from knowledge_agent.ingestion.chunker import Chunk
from knowledge_agent.ingestion.loader import SourceDocument
from knowledge_agent.ingestion.store import store_document
from knowledge_agent.retrieval.hybrid_search import hybrid_search

DIMENSIONS = 1024
DOCUMENT = SourceDocument(
    source_path="content/handbook/security/hybrid-search-test.md",
    url="https://example.test/security/hybrid-search-test/",
    title="Hybrid Search Test",
    section="security",
    content="## Meaning\n\nClosest meaning.\n\n## Both\n\nMeaning and words.",
)
CHUNKS = [
    Chunk(position=0, heading_path="Hybrid Search Test > Meaning", content="Closest by meaning only."),
    Chunk(position=1, heading_path="Hybrid Search Test > Both", content="Zorblaxing needs quimbyzar approval."),
]


def vector(first: float, second: float) -> list[float]:
    return [first, second] + [0.0] * (DIMENSIONS - 2)


EMBEDDINGS = [vector(1.0, 0.0), vector(0.8, 0.6)]


class FakeClient:
    async def embed(self, model: str, input: str) -> SimpleNamespace:
        return SimpleNamespace(embeddings=[vector(1.0, 0.0)])


async def test_chunk_found_by_both_searches_comes_before_the_closest_vector(connection):
    await store_document(connection, DOCUMENT, "abc123", CHUNKS, EMBEDDINGS)

    results = await hybrid_search(connection, FakeClient(), "fake-model", "zorblaxing quimbyzar", k=2)

    assert [result.heading_path for result in results] == [
        "Hybrid Search Test > Both",
        "Hybrid Search Test > Meaning",
    ]


async def test_k_limits_the_number_of_results(connection):
    await store_document(connection, DOCUMENT, "abc123", CHUNKS, EMBEDDINGS)

    results = await hybrid_search(connection, FakeClient(), "fake-model", "zorblaxing quimbyzar", k=1)

    assert len(results) == 1
