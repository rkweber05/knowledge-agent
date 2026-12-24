EMBEDDING = "[" + ",".join(["0.1"] * 1024) + "]"


async def test_document_and_chunk_can_be_inserted_and_read(connection):
    document_id = await connection.fetchval(
        """
        INSERT INTO documents (source_path, url, title, section, source_commit, content_hash)
        VALUES ('test.md', 'https://example.test/test', 'Test', 'security', 'abc123', 'hash')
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
