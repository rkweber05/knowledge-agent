from types import SimpleNamespace

from knowledge_agent.ingestion.chunker import Chunk
from knowledge_agent.ingestion.embedder import BATCH_SIZE, embed_chunks, embedding_text


class FakeClient:
    def __init__(self) -> None:
        self.batches: list[list[str]] = []

    async def embed(self, model: str, input: list[str]) -> SimpleNamespace:
        self.batches.append(input)
        return SimpleNamespace(embeddings=[[float(len(text))] for text in input])


def make_chunk(position: int) -> Chunk:
    return Chunk(position=position, heading_path="Access Policy > Reviews", content="x" * (position + 1))


def test_embedding_text_puts_the_heading_path_before_the_content():
    chunk = Chunk(position=0, heading_path="Access Policy > Reviews", content="Reviewed every quarter.")

    assert embedding_text(chunk) == "Access Policy > Reviews\n\nReviewed every quarter."


async def test_chunks_are_sent_in_batches():
    client = FakeClient()
    chunks = [make_chunk(position) for position in range(BATCH_SIZE * 2 + 6)]

    await embed_chunks(client, "fake-model", chunks)

    assert [len(batch) for batch in client.batches] == [BATCH_SIZE, BATCH_SIZE, 6]


async def test_each_chunk_gets_its_embedding_in_the_same_order():
    client = FakeClient()
    chunks = [make_chunk(position) for position in range(BATCH_SIZE + 3)]

    embeddings = await embed_chunks(client, "fake-model", chunks)

    assert embeddings == [[float(len(embedding_text(chunk)))] for chunk in chunks]
