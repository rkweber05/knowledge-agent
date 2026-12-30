from knowledge_agent.config import Settings
from knowledge_agent.db import create_pool


async def test_pool_connections_understand_the_vector_type():
    pool = await create_pool(Settings())
    try:
        async with pool.acquire() as connection:
            vector = await connection.fetchval("SELECT '[1,2,3]'::vector")
    finally:
        await pool.close()

    assert vector.to_list() == [1.0, 2.0, 3.0]
