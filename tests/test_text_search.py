from knowledge_agent.ingestion.chunker import Chunk
from knowledge_agent.ingestion.loader import SourceDocument
from knowledge_agent.ingestion.store import store_document
from knowledge_agent.retrieval.text_search import text_search

DOCUMENT = SourceDocument(
    source_path="content/handbook/security/text-search-test.md",
    url="https://example.test/security/text-search-test/",
    title="Text Search Test",
    section="security",
    content="## Both\n\nBoth words.\n\n## One\n\nOne word.\n\n## None\n\nNo word.",
)
CHUNKS = [
    Chunk(position=0, heading_path="Text Search Test > None", content="Nothing relevant in this chunk."),
    Chunk(position=1, heading_path="Text Search Test > One", content="Quimbyzar is on vacation."),
    Chunk(position=2, heading_path="Text Search Test > Both", content="Zorblaxing needs quimbyzar approval."),
]
EMBEDDINGS = [[0.0] * 1024 for _ in CHUNKS]


async def test_chunks_with_more_of_the_question_words_come_first(connection):
    await store_document(connection, DOCUMENT, "abc123", CHUNKS, EMBEDDINGS)

    results = await text_search(connection, "zorblaxing quimbyzar", k=5)

    assert [result.heading_path for result in results] == [
        "Text Search Test > Both",
        "Text Search Test > One",
    ]
    assert results[0].source_path == DOCUMENT.source_path
    assert results[0].url == DOCUMENT.url
    assert results[0].score > results[1].score


async def test_words_match_by_their_stem(connection):
    await store_document(connection, DOCUMENT, "abc123", CHUNKS, EMBEDDINGS)

    results = await text_search(connection, "who zorblaxed?", k=5)

    assert [result.heading_path for result in results] == ["Text Search Test > Both"]


async def test_k_limits_the_number_of_results(connection):
    await store_document(connection, DOCUMENT, "abc123", CHUNKS, EMBEDDINGS)

    results = await text_search(connection, "zorblaxing quimbyzar", k=1)

    assert len(results) == 1


async def test_question_without_searchable_words_returns_nothing(connection):
    results = await text_search(connection, "what is the", k=5)

    assert results == []
