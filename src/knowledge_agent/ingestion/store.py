import asyncpg

from knowledge_agent.ingestion.chunker import Chunk
from knowledge_agent.ingestion.loader import SourceDocument

INSERT_DOCUMENT = """
    INSERT INTO documents (source_path, url, title, section, source_commit)
    VALUES ($1, $2, $3, $4, $5)
    RETURNING id
"""

INSERT_CHUNK = """
    INSERT INTO chunks (document_id, position, heading_path, content, embedding)
    VALUES ($1, $2, $3, $4, $5)
"""


async def store_document(
    connection: asyncpg.Connection,
    document: SourceDocument,
    source_commit: str,
    chunks: list[Chunk],
    embeddings: list[list[float]],
) -> None:
    async with connection.transaction():
        document_id = await connection.fetchval(
            INSERT_DOCUMENT,
            document.source_path,
            document.url,
            document.title,
            document.section,
            source_commit,
        )
        rows = [
            (document_id, chunk.position, chunk.heading_path, chunk.content, embedding)
            for chunk, embedding in zip(chunks, embeddings, strict=True)
        ]
        await connection.executemany(INSERT_CHUNK, rows)
