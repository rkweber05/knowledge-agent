from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from dataclasses import asdict
from functools import partial
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent
from ollama import AsyncClient, ChatResponse
from pydantic import BaseModel, Field
from starlette.datastructures import State

from knowledge_agent.config import Settings
from knowledge_agent.db import create_pool
from knowledge_agent.generation.answer import build_answer, numbered_sources
from knowledge_agent.generation.generator import stream_answer
from knowledge_agent.request_metrics import RequestMetrics, configure_request_log, log_request
from knowledge_agent.retrieval.search import DEFAULT_MODE, Search, build_search
from knowledge_agent.retrieval.vector_search import SearchResult

AnswerStream = Callable[[str, list[SearchResult]], AsyncIterator[ChatResponse]]


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    k: int = Field(default=5, ge=1, le=10)


def pooled_search(state: State) -> Search:
    async def search(question: str, k: int) -> list[SearchResult]:
        async with state.pool.acquire() as connection:
            run = build_search(DEFAULT_MODE, connection, state.client, state.settings)
            return await run(question, k)

    return search


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_request_log()
    settings = Settings()
    app.state.settings = settings
    app.state.client = AsyncClient(host=settings.ollama_host)
    app.state.pool = await create_pool(settings)
    await pooled_search(app.state)("warm up", 1)
    yield
    await app.state.pool.close()


def get_search(request: Request) -> Search:
    return pooled_search(request.app.state)


def get_answer_stream(request: Request) -> AnswerStream:
    state = request.app.state
    return partial(stream_answer, state.client, state.settings.chat_model)


app = FastAPI(title="Knowledge Agent", lifespan=lifespan)


@app.post("/ask", response_class=EventSourceResponse)
async def ask(
    body: AskRequest,
    search: Annotated[Search, Depends(get_search)],
    answer_stream: Annotated[AnswerStream, Depends(get_answer_stream)],
) -> AsyncIterator[ServerSentEvent]:
    metrics = RequestMetrics()
    results = await search(body.question, body.k)
    metrics.mark_search()
    sources = [asdict(source) for source in numbered_sources(results)]
    yield ServerSentEvent(event="sources", data=sources)
    text = ""
    async for chunk in answer_stream(body.question, results):
        metrics.read_chunk(chunk)
        piece = chunk.message.content
        if not piece:
            continue
        text += piece
        yield ServerSentEvent(event="token", data={"text": piece})
    answer = build_answer(text.strip(), results)
    cited = [source.number for source in answer.sources]
    outcome = {"refused": answer.refused, "cited": cited, **metrics.finish()}
    log_request({"question_chars": len(body.question), "k": body.k, **outcome})
    yield ServerSentEvent(event="done", data=outcome)
