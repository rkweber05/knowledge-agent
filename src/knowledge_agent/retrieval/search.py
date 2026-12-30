from collections.abc import Awaitable, Callable
from functools import partial

import asyncpg
from ollama import AsyncClient

from knowledge_agent.config import Settings
from knowledge_agent.retrieval.hybrid_search import hybrid_search
from knowledge_agent.retrieval.rerank_search import rerank_search
from knowledge_agent.retrieval.reranker import load_reranker
from knowledge_agent.retrieval.text_search import text_search
from knowledge_agent.retrieval.vector_search import SearchResult, vector_search

Search = Callable[[str, int], Awaitable[list[SearchResult]]]

SEARCH_MODES = ("vector", "text", "hybrid", "rerank")
DEFAULT_MODE = "rerank"


def build_search(
    mode: str, connection: asyncpg.Connection, client: AsyncClient, settings: Settings
) -> Search:
    model = settings.embedding_model
    if mode == "text":
        return partial(text_search, connection)
    if mode == "hybrid":
        return partial(hybrid_search, connection, client, model)
    if mode == "rerank":
        scorer = load_reranker(settings.reranker_model)
        return partial(rerank_search, connection, client, model, scorer)
    return partial(vector_search, connection, client, model)
