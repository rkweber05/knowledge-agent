from pathlib import Path

from knowledge_agent.ingestion.loader import corpus_paths, load_corpus

CORPUS_ROOT = Path("data/corpus/handbook")


def main() -> None:
    documents = load_corpus(CORPUS_ROOT)
    skipped = len(corpus_paths(CORPUS_ROOT)) - len(documents)
    print(f"Loaded {len(documents)} documents, skipped {skipped} with too little content")


if __name__ == "__main__":
    main()
