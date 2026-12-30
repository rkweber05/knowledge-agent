from dataclasses import dataclass

import asyncpg
from ollama import AsyncClient

SEARCH = """
    SELECT chunks.id AS chunk_id,
           1 - (chunks.embedding <=> $1) AS score,
           documents.source_path,
           documents.title,
           documents.url,
           chunks.heading_path,
           chunks.content
    FROM chunks
    JOIN documents ON documents.id = chunks.document_id
    ORDER BY chunks.embedding <=> $1
    LIMIT $2
"""


@dataclass(frozen=True)
class SearchResult:
    chunk_id: int
    score: float
    source_path: str
    title: str
    url: str
    heading_path: str
    content: str


async def embed_question(client: AsyncClient, model: str, question: str) -> list[float]:
    response = await client.embed(model=model, input=question)
    return response.embeddings[0]


async def search_by_embedding(
    connection: asyncpg.Connection, embedding: list[float], k: int
) -> list[SearchResult]:
    rows = await connection.fetch(SEARCH, embedding, k)
    return [SearchResult(**row) for row in rows]


async def vector_search(
    connection: asyncpg.Connection,
    client: AsyncClient,
    model: str,
    question: str,
    k: int = 5,
) -> list[SearchResult]:
    embedding = await embed_question(client, model, question)
    return await search_by_embedding(connection, embedding, k)
