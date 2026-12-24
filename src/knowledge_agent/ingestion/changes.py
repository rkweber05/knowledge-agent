from knowledge_agent.ingestion.loader import SourceDocument

StoredHashes = dict[str, str]


def changed_documents(documents: list[SourceDocument], stored: StoredHashes) -> list[SourceDocument]:
    return [document for document in documents if stored.get(document.source_path) != document.content_hash]


def removed_paths(documents: list[SourceDocument], stored: StoredHashes) -> list[str]:
    current = {document.source_path for document in documents}
    return sorted(set(stored) - current)
