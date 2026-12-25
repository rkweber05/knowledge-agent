from ollama import AsyncClient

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
