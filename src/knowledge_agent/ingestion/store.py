import asyncpg

from knowledge_agent.ingestion.chunker import Chunk
from knowledge_agent.ingestion.loader import SourceDocument

DELETE_DOCUMENTS = "DELETE FROM documents WHERE source_path = ANY($1)"

INSERT_DOCUMENT = """
    INSERT INTO documents (source_path, url, title, section, source_commit, content_hash)
    VALUES ($1, $2, $3, $4, $5, $6)
    RETURNING id
"""

INSERT_CHUNK = """
    INSERT INTO chunks (document_id, position, heading_path, content, embedding)
    VALUES ($1, $2, $3, $4, $5)
"""


async def stored_hashes(connection: asyncpg.Connection) -> dict[str, str]:
    rows = await connection.fetch("SELECT source_path, content_hash FROM documents")
    return {row["source_path"]: row["content_hash"] for row in rows}


async def delete_documents(connection: asyncpg.Connection, source_paths: list[str]) -> None:
    await connection.execute(DELETE_DOCUMENTS, source_paths)


async def count_rows(connection: asyncpg.Connection) -> tuple[int, int]:
    documents = await connection.fetchval("SELECT count(*) FROM documents")
    chunks = await connection.fetchval("SELECT count(*) FROM chunks")
    return documents, chunks


async def store_document(
    connection: asyncpg.Connection,
    document: SourceDocument,
    source_commit: str,
    chunks: list[Chunk],
    embeddings: list[list[float]],
) -> None:
    async with connection.transaction():
        await delete_documents(connection, [document.source_path])
        document_id = await connection.fetchval(
            INSERT_DOCUMENT,
            document.source_path,
            document.url,
            document.title,
            document.section,
            source_commit,
            document.content_hash,
        )
        rows = [
            (document_id, chunk.position, chunk.heading_path, chunk.content, embedding)
            for chunk, embedding in zip(chunks, embeddings, strict=True)
        ]
        await connection.executemany(INSERT_CHUNK, rows)
