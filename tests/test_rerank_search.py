from types import SimpleNamespace

from knowledge_agent.ingestion.chunker import Chunk
from knowledge_agent.ingestion.loader import SourceDocument
from knowledge_agent.ingestion.store import store_document
from knowledge_agent.retrieval.rerank_search import rerank_search

DIMENSIONS = 1024
DOCUMENT = SourceDocument(
    source_path="content/handbook/security/rerank-search-test.md",
    url="https://example.test/security/rerank-search-test/",
    title="Rerank Search Test",
    section="security",
    content="## Closest\n\nClosest vector.\n\n## Relevant\n\nRelevant text.",
)
CHUNKS = [
    Chunk(position=0, heading_path="Rerank Search Test > Closest", content="Closest by vector only."),
    Chunk(position=1, heading_path="Rerank Search Test > Relevant", content="Zorblaxing needs approval."),
]


def vector(first: float, second: float) -> list[float]:
    return [first, second] + [0.0] * (DIMENSIONS - 2)


EMBEDDINGS = [vector(1.0, 0.0), vector(0.8, 0.6)]


class FakeClient:
    async def embed(self, model: str, input: str) -> SimpleNamespace:
        return SimpleNamespace(embeddings=[vector(1.0, 0.0)])


class KeywordScorer:
    def predict(self, pairs: list[tuple[str, str]], batch_size: int) -> list[float]:
        return [float("Zorblaxing" in passage) for _, passage in pairs]


async def test_candidate_preferred_by_the_scorer_comes_before_the_closest_vector(connection):
    await store_document(connection, DOCUMENT, "abc123", CHUNKS, EMBEDDINGS)

    results = await rerank_search(connection, FakeClient(), "fake-model", KeywordScorer(), "who zorblaxes?", k=2)

    assert [result.heading_path for result in results] == [
        "Rerank Search Test > Relevant",
        "Rerank Search Test > Closest",
    ]


async def test_k_limits_the_number_of_results(connection):
    await store_document(connection, DOCUMENT, "abc123", CHUNKS, EMBEDDINGS)

    results = await rerank_search(connection, FakeClient(), "fake-model", KeywordScorer(), "who zorblaxes?", k=1)

    assert len(results) == 1
