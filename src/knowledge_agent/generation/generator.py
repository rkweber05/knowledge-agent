from collections.abc import AsyncIterator

from ollama import AsyncClient, ChatResponse

from knowledge_agent.generation.prompt import build_messages
from knowledge_agent.retrieval.vector_search import SearchResult

OPTIONS = {"temperature": 0, "num_predict": 1200}


async def generate_answer(
    client: AsyncClient, model: str, question: str, results: list[SearchResult]
) -> str:
    response = await client.chat(
        model=model,
        messages=build_messages(question, results),
        think=False,
        options=OPTIONS,
    )
    return response.message.content.strip()


async def stream_answer(
    client: AsyncClient, model: str, question: str, results: list[SearchResult]
) -> AsyncIterator[ChatResponse]:
    stream = await client.chat(
        model=model,
        messages=build_messages(question, results),
        think=False,
        options=OPTIONS,
        stream=True,
    )
    async for chunk in stream:
        yield chunk
