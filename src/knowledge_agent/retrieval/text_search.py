import asyncpg

from knowledge_agent.retrieval.vector_search import SearchResult

SEARCH = """
    SELECT chunks.id AS chunk_id,
           ts_rank(chunks.search_vector, question.any_term, 1) AS score,
           documents.source_path,
           documents.title,
           documents.url,
           chunks.heading_path,
           chunks.content
    FROM chunks
    JOIN documents ON documents.id = chunks.document_id
    CROSS JOIN (
        SELECT replace(plainto_tsquery('english', $1)::text, '&', '|')::tsquery AS any_term
    ) AS question
    WHERE chunks.search_vector @@ question.any_term
    ORDER BY score DESC, chunks.id
    LIMIT $2
"""


async def text_search(connection: asyncpg.Connection, question: str, k: int = 5) -> list[SearchResult]:
    rows = await connection.fetch(SEARCH, question, k)
    return [SearchResult(**row) for row in rows]
