import pytest

from knowledge_agent.config import Settings
from knowledge_agent.db import connect


@pytest.fixture
async def connection():
    connection = await connect(Settings())
    transaction = connection.transaction()
    await transaction.start()
    yield connection
    await transaction.rollback()
    await connection.close()
