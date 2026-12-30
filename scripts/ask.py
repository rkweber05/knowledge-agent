import argparse
import asyncio

from ollama import AsyncClient

from knowledge_agent.config import Settings
from knowledge_agent.db import connect
from knowledge_agent.generation.answer import Answer, build_answer
from knowledge_agent.generation.generator import generate_answer
from knowledge_agent.retrieval.search import DEFAULT_MODE, build_search


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Answer a question using the corpus as sources.")
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=5, help="number of chunks sent as sources")
    return parser.parse_args()


def show(answer: Answer) -> None:
    print(answer.text)
    if not answer.sources:
        return
    print("\nSources:")
    for source in answer.sources:
        print(f"[{source.number}] {source.heading_path}")
        print(f"    {source.url}")


async def main() -> None:
    arguments = parse_arguments()
    settings = Settings()
    client = AsyncClient(host=settings.ollama_host)
    connection = await connect(settings)
    try:
        search = build_search(DEFAULT_MODE, connection, client, settings)
        results = await search(arguments.question, arguments.k)
    finally:
        await connection.close()
    text = await generate_answer(client, settings.chat_model, arguments.question, results)
    show(build_answer(text, results))


if __name__ == "__main__":
    asyncio.run(main())
