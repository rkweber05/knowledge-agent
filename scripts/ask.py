import argparse
import asyncio

from ollama import AsyncClient

from knowledge_agent.config import Settings
from knowledge_agent.db import connect
from knowledge_agent.generation.generator import generate_answer
from knowledge_agent.retrieval.vector_search import SearchResult, vector_search


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Answer a question using the corpus as sources.")
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=5, help="number of chunks sent as sources")
    return parser.parse_args()


def show_source(number: int, result: SearchResult) -> None:
    print(f"[{number}] {result.heading_path}")
    print(f"    {result.url}")


async def main() -> None:
    arguments = parse_arguments()
    settings = Settings()
    client = AsyncClient(host=settings.ollama_host)
    connection = await connect(settings)
    try:
        results = await vector_search(
            connection, client, settings.embedding_model, arguments.question, arguments.k
        )
    finally:
        await connection.close()
    answer = await generate_answer(client, settings.chat_model, arguments.question, results)
    print(f"{answer}\n\nSources:")
    for number, result in enumerate(results, start=1):
        show_source(number, result)


if __name__ == "__main__":
    asyncio.run(main())
