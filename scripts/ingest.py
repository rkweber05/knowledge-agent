import asyncio
from pathlib import Path

from ollama import AsyncClient

from knowledge_agent.config import Settings
from knowledge_agent.ingestion.chunker import chunk_document
from knowledge_agent.ingestion.embedder import embed_chunks
from knowledge_agent.ingestion.loader import corpus_paths, load_corpus

CORPUS_ROOT = Path("data/corpus/handbook")


async def main() -> None:
    settings = Settings()

    documents = load_corpus(CORPUS_ROOT)
    skipped = len(corpus_paths(CORPUS_ROOT)) - len(documents)
    print(f"Loaded {len(documents)} documents, skipped {skipped} with too little content")

    chunks = [chunk for document in documents for chunk in chunk_document(document)]
    print(f"Split into {len(chunks)} chunks")

    print("Generating embeddings, this takes a few minutes...")
    client = AsyncClient(host=settings.ollama_host)
    embeddings = await embed_chunks(client, settings.embedding_model, chunks)
    print(f"Generated {len(embeddings)} embeddings with {len(embeddings[0])} dimensions")


if __name__ == "__main__":
    asyncio.run(main())
