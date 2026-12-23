import asyncpg
import pytest

from knowledge_agent.ingestion.chunker import Chunk
from knowledge_agent.ingestion.loader import SourceDocument
from knowledge_agent.ingestion.store import store_document

DOCUMENT = SourceDocument(
    source_path="content/handbook/security/test-policy.md",
    url="https://example.test/security/test-policy/",
    title="Test Policy",
    section="security",
    content="## Reviews\n\nReviewed every quarter.\n\n## Exceptions\n\nAsk the owner.",
)
CHUNKS = [
    Chunk(position=0, heading_path="Test Policy > Reviews", content="## Reviews\n\nReviewed every quarter."),
    Chunk(position=1, heading_path="Test Policy > Exceptions", content="## Exceptions\n\nAsk the owner."),
]
EMBEDDINGS = [[0.1] * 1024, [0.2] * 1024]

COUNT_DOCUMENTS = "SELECT count(*) FROM documents WHERE source_path = $1"


async def test_document_is_stored_with_its_chunks(connection):
    await store_document(connection, DOCUMENT, "abc123", CHUNKS, EMBEDDINGS)

    rows = await connection.fetch(
        """
        SELECT documents.title, documents.source_commit, chunks.position,
               chunks.heading_path, chunks.embedding
        FROM chunks
        JOIN documents ON documents.id = chunks.document_id
        WHERE documents.source_path = $1
        ORDER BY chunks.position
        """,
        DOCUMENT.source_path,
    )

    assert [row["heading_path"] for row in rows] == ["Test Policy > Reviews", "Test Policy > Exceptions"]
    assert rows[0]["title"] == "Test Policy"
    assert rows[0]["source_commit"] == "abc123"
    assert rows[1]["embedding"].to_list() == pytest.approx(EMBEDDINGS[1])


async def test_document_is_not_stored_when_a_chunk_fails(connection):
    wrong_size = [[0.1] * 1024, [0.2] * 3]

    with pytest.raises(asyncpg.DataError):
        await store_document(connection, DOCUMENT, "abc123", CHUNKS, wrong_size)

    assert await connection.fetchval(COUNT_DOCUMENTS, DOCUMENT.source_path) == 0
