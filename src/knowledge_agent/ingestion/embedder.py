from itertools import batched

from ollama import AsyncClient

from knowledge_agent.ingestion.chunker import Chunk

BATCH_SIZE = 32


def embedding_text(chunk: Chunk) -> str:
    return f"{chunk.heading_path}\n\n{chunk.content}"


async def embed_chunks(client: AsyncClient, model: str, chunks: list[Chunk]) -> list[list[float]]:
    embeddings: list[list[float]] = []
    for batch in batched(chunks, BATCH_SIZE):
        texts = [embedding_text(chunk) for chunk in batch]
        response = await client.embed(model=model, input=texts)
        embeddings.extend(response.embeddings)
    return embeddings
