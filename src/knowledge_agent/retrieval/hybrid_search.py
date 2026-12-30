import asyncio

import asyncpg
from ollama import AsyncClient

from knowledge_agent.retrieval.fusion import reciprocal_rank_fusion
from knowledge_agent.retrieval.text_search import text_search
from knowledge_agent.retrieval.vector_search import SearchResult, embed_question, search_by_embedding

CANDIDATES = 20


async def hybrid_search(
    connection: asyncpg.Connection,
    client: AsyncClient,
    model: str,
    question: str,
    k: int = 5,
) -> list[SearchResult]:
    embedding, text_results = await asyncio.gather(
        embed_question(client, model, question),
        text_search(connection, question, CANDIDATES),
    )
    vector_results = await search_by_embedding(connection, embedding, CANDIDATES)
    return reciprocal_rank_fusion([vector_results, text_results])[:k]
