import argparse
import asyncio
import subprocess
from pathlib import Path

import asyncpg
from ollama import AsyncClient

from knowledge_agent.config import Settings
from knowledge_agent.db import connect
from knowledge_agent.ingestion.changes import changed_documents, removed_paths
from knowledge_agent.ingestion.chunker import chunk_document
from knowledge_agent.ingestion.embedder import embed_chunks
from knowledge_agent.ingestion.loader import SourceDocument, corpus_paths, load_corpus
from knowledge_agent.ingestion.store import count_rows, delete_documents, store_document, stored_hashes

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


async def ingest(connection: asyncpg.Connection, client: AsyncClient, model: str, force: bool) -> None:
    documents = load_corpus(CORPUS_ROOT)
    skipped = len(corpus_paths(CORPUS_ROOT)) - len(documents)
    print(f"Loaded {len(documents)} documents, skipped {skipped} with too little content")

    stored = await stored_hashes(connection)
    changed = documents if force else changed_documents(documents, stored)
    removed = removed_paths(documents, stored)
    unchanged = len(documents) - len(changed)
    print(f"{len(changed)} to ingest, {unchanged} unchanged, {len(removed)} to remove")

    await delete_documents(connection, removed)
    source_commit = corpus_commit()
    for document in changed:
        await ingest_document(connection, client, model, document, source_commit)

    total_documents, total_chunks = await count_rows(connection)
    print(f"Database has {total_documents} documents and {total_chunks} chunks")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest the corpus into the database.")
    parser.add_argument("--force", action="store_true", help="ingest every document, even if unchanged")
    return parser.parse_args()


async def main() -> None:
    arguments = parse_arguments()
    settings = Settings()
    client = AsyncClient(host=settings.ollama_host)
    connection = await connect(settings)
    try:
        await ingest(connection, client, settings.embedding_model, arguments.force)
    finally:
        await connection.close()


if __name__ == "__main__":
    asyncio.run(main())
