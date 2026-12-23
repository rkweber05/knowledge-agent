import asyncpg
from pgvector.asyncpg import register_vector

from knowledge_agent.config import Settings


async def connect(settings: Settings) -> asyncpg.Connection:
    connection = await asyncpg.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        user=settings.postgres_user,
        password=settings.postgres_password.get_secret_value(),
        database=settings.postgres_db,
    )
    await register_vector(connection)
    return connection
