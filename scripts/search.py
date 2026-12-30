import argparse
import asyncio

from ollama import AsyncClient

from knowledge_agent.config import Settings
from knowledge_agent.db import connect
from knowledge_agent.retrieval.search import DEFAULT_MODE, SEARCH_MODES, build_search
from knowledge_agent.retrieval.vector_search import SearchResult

PREVIEW_LENGTH = 160


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Search the corpus for the closest chunks.")
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=5, help="number of chunks to return")
    parser.add_argument("--mode", choices=SEARCH_MODES, default=DEFAULT_MODE)
    return parser.parse_args()


def show(position: int, result: SearchResult) -> None:
    preview = " ".join(result.content.split())[:PREVIEW_LENGTH]
    print(f"{position}. {result.score:.3f}  {result.heading_path}")
    print(f"   {result.url}")
    print(f"   {preview}\n")


async def main() -> None:
    arguments = parse_arguments()
    settings = Settings()
    client = AsyncClient(host=settings.ollama_host)
    connection = await connect(settings)
    try:
        search = build_search(arguments.mode, connection, client, settings)
        results = await search(arguments.question, arguments.k)
    finally:
        await connection.close()
    for position, result in enumerate(results, start=1):
        show(position, result)


if __name__ == "__main__":
    asyncio.run(main())
