import asyncio

import asyncpg
from ollama import AsyncClient

from knowledge_agent.retrieval.reranker import Scorer, rerank
from knowledge_agent.retrieval.vector_search import SearchResult, vector_search

CANDIDATES = 20


async def rerank_search(
    connection: asyncpg.Connection,
    client: AsyncClient,
    model: str,
    scorer: Scorer,
    question: str,
    k: int = 5,
) -> list[SearchResult]:
    candidates = await vector_search(connection, client, model, question, CANDIDATES)
    ranked = await asyncio.to_thread(rerank, scorer, question, candidates)
    return ranked[:k]
