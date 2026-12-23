import asyncpg
import pytest

from knowledge_agent.config import Settings

EMBEDDING = "[" + ",".join(["0.1"] * 1024) + "]"


@pytest.fixture
async def connection():
    settings = Settings()
    connection = await asyncpg.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        user=settings.postgres_user,
        password=settings.postgres_password.get_secret_value(),
        database=settings.postgres_db,
    )
    transaction = connection.transaction()
    await transaction.start()
    yield connection
    await transaction.rollback()
    await connection.close()


async def test_document_and_chunk_can_be_inserted_and_read(connection):
    document_id = await connection.fetchval(
        """
        INSERT INTO documents (source_path, url, title, section, source_commit)
        VALUES ('test.md', 'https://example.test/test', 'Test', 'security', 'abc123')
        RETURNING id
        """
    )
    await connection.execute(
        """
        INSERT INTO chunks (document_id, position, heading_path, content, embedding)
        VALUES ($1, 0, 'Test', 'Report a security incident', $2::text::vector)
        """,
        document_id,
        EMBEDDING,
    )

    row = await connection.fetchrow(
        """
        SELECT documents.title, chunks.content
        FROM chunks
        JOIN documents ON documents.id = chunks.document_id
        WHERE documents.id = $1
        """,
        document_id,
    )

    assert row["title"] == "Test"
    assert row["content"] == "Report a security incident"
