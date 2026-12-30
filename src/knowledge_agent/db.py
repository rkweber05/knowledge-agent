import asyncpg
from pgvector.asyncpg import register_vector

from knowledge_agent.config import Settings


def connection_arguments(settings: Settings) -> dict:
    return {
        "host": settings.postgres_host,
        "port": settings.postgres_port,
        "user": settings.postgres_user,
        "password": settings.postgres_password.get_secret_value(),
        "database": settings.postgres_db,
    }


async def connect(settings: Settings) -> asyncpg.Connection:
    connection = await asyncpg.connect(**connection_arguments(settings))
    await register_vector(connection)
    return connection


async def create_pool(settings: Settings) -> asyncpg.Pool:
    return await asyncpg.create_pool(**connection_arguments(settings), init=register_vector)
