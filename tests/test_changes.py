from dataclasses import replace

from knowledge_agent.ingestion.changes import changed_documents, removed_paths
from knowledge_agent.ingestion.loader import SourceDocument

POLICY = SourceDocument(
    source_path="content/handbook/security/policy.md",
    url="https://example.test/security/policy/",
    title="Policy",
    section="security",
    content="Access is reviewed every quarter.",
)
GUIDE = replace(POLICY, source_path="content/handbook/security/guide.md", title="Guide")


def test_content_hash_is_the_same_for_the_same_content():
    assert POLICY.content_hash == replace(POLICY).content_hash


def test_content_hash_changes_with_the_content_or_the_title():
    assert POLICY.content_hash != replace(POLICY, content="Access is reviewed every month.").content_hash
    assert POLICY.content_hash != replace(POLICY, title="Access Policy").content_hash


def test_unchanged_document_is_not_ingested_again():
    stored = {POLICY.source_path: POLICY.content_hash}

    assert changed_documents([POLICY], stored) == []


def test_new_and_modified_documents_are_ingested():
    modified = replace(POLICY, content="Access is reviewed every month.")
    stored = {POLICY.source_path: POLICY.content_hash}

    assert changed_documents([modified, GUIDE], stored) == [modified, GUIDE]


def test_document_missing_from_the_corpus_is_removed():
    stored = {POLICY.source_path: POLICY.content_hash, GUIDE.source_path: GUIDE.content_hash}

    assert removed_paths([POLICY], stored) == [GUIDE.source_path]
