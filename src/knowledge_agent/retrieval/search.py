from collections.abc import Awaitable, Callable
from functools import partial

import asyncpg
from ollama import AsyncClient

from knowledge_agent.retrieval.hybrid_search import hybrid_search
from knowledge_agent.retrieval.text_search import text_search
from knowledge_agent.retrieval.vector_search import SearchResult, vector_search

Search = Callable[[str, int], Awaitable[list[SearchResult]]]

SEARCH_MODES = ("vector", "text", "hybrid")


def build_search(mode: str, connection: asyncpg.Connection, client: AsyncClient, model: str) -> Search:
    if mode == "text":
        return partial(text_search, connection)
    if mode == "hybrid":
        return partial(hybrid_search, connection, client, model)
    return partial(vector_search, connection, client, model)
