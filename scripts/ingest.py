import asyncio
import subprocess
from pathlib import Path

import asyncpg
from ollama import AsyncClient

from knowledge_agent.config import Settings
from knowledge_agent.db import connect
from knowledge_agent.ingestion.chunker import chunk_document
from knowledge_agent.ingestion.embedder import embed_chunks
from knowledge_agent.ingestion.loader import SourceDocument, corpus_paths, load_corpus
from knowledge_agent.ingestion.store import store_document

CORPUS_ROOT = Path("data/corpus/handbook")


def corpus_commit() -> str:
    command = ["git", "-C", str(CORPUS_ROOT), "rev-parse", "HEAD"]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()


async def ingest_document(
    connection: asyncpg.Connection,
    client: AsyncClient,
    model: str,
    document: SourceDocument,
    source_commit: str,
) -> int:
    chunks = chunk_document(document)
    embeddings = await embed_chunks(client, model, chunks)
    await store_document(connection, document, source_commit, chunks, embeddings)
    return len(chunks)


async def main() -> None:
    settings = Settings()

    documents = load_corpus(CORPUS_ROOT)
    skipped = len(corpus_paths(CORPUS_ROOT)) - len(documents)
    print(f"Loaded {len(documents)} documents, skipped {skipped} with too little content")

    print("Embedding and storing the chunks, this takes a few minutes...")
    source_commit = corpus_commit()
    client = AsyncClient(host=settings.ollama_host)
    connection = await connect(settings)
    try:
        stored = [
            await ingest_document(connection, client, settings.embedding_model, document, source_commit)
            for document in documents
        ]
    finally:
        await connection.close()
    print(f"Stored {len(stored)} documents with {sum(stored)} chunks")


if __name__ == "__main__":
    asyncio.run(main())
