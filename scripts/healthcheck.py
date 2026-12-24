import asyncio
import sys
from collections.abc import Awaitable

import asyncpg
from ollama import AsyncClient

from knowledge_agent.config import Settings


async def check_database(settings: Settings) -> str:
    connection = await asyncpg.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        user=settings.postgres_user,
        password=settings.postgres_password.get_secret_value(),
        database=settings.postgres_db,
    )
    try:
        version = await connection.fetchval("SHOW server_version")
    finally:
        await connection.close()
    return f"Postgres {version}"


async def check_chat(client: AsyncClient, model: str) -> str:
    response = await client.chat(
        model=model,
        messages=[{"role": "user", "content": "Reply with the single word: ok"}],
        think=False,
    )
    return f"{model} replied {response.message.content.strip()!r}"


async def check_embedding(client: AsyncClient, model: str) -> str:
    response = await client.embed(model=model, input="healthcheck")
    return f"{model} returned {len(response.embeddings[0])} dimensions"


async def report(name: str, check: Awaitable[str]) -> bool:
    try:
        print(f"OK    {name}: {await check}")
        return True
    except Exception as error:
        print(f"FAIL  {name}: {error!r}")
        return False


async def main() -> int:
    settings = Settings()
    client = AsyncClient(host=settings.ollama_host)
    results = [
        await report("database", check_database(settings)),
        await report("chat", check_chat(client, settings.chat_model)),
        await report("embedding", check_embedding(client, settings.embedding_model)),
    ]
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
