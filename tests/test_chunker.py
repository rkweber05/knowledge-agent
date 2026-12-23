from knowledge_agent.ingestion.chunker import MAX_CHUNK_LENGTH, chunk_document
from knowledge_agent.ingestion.loader import SourceDocument

PARAGRAPH = "Access to production systems is reviewed every quarter by the system owner. " * 4


def make_document(content: str) -> SourceDocument:
    return SourceDocument(
        source_path="content/handbook/security/policy.md",
        url="https://example.test/policy/",
        title="Access Policy",
        section="security",
        content=content,
    )


def test_each_section_becomes_a_chunk_with_its_heading_path():
    document = make_document(f"## Reviews\n\n{PARAGRAPH}\n\n### Exceptions\n\n{PARAGRAPH}")

    chunks = chunk_document(document)

    assert [chunk.heading_path for chunk in chunks] == [
        "Access Policy > Reviews",
        "Access Policy > Reviews > Exceptions",
    ]
    assert chunks[1].content.startswith("### Exceptions")


def test_sibling_heading_replaces_the_previous_one_in_the_path():
    document = make_document(f"## Reviews\n\n{PARAGRAPH}\n\n## Offboarding\n\n{PARAGRAPH}")

    chunks = chunk_document(document)

    assert chunks[1].heading_path == "Access Policy > Offboarding"


def test_hash_inside_code_block_is_not_a_heading():
    document = make_document(f"## Setup\n\n{PARAGRAPH}\n\n```\n# install the agent\n```")

    chunks = chunk_document(document)

    assert len(chunks) == 1
    assert "# install the agent" in chunks[0].content


def test_large_section_is_split_between_paragraphs():
    paragraphs = [f"Paragraph {number}. {PARAGRAPH}" for number in range(8)]
    document = make_document("## Reviews\n\n" + "\n\n".join(paragraphs))

    chunks = chunk_document(document)

    assert len(chunks) > 1
    assert all(len(chunk.content) <= MAX_CHUNK_LENGTH for chunk in chunks)
    assert all(chunk.heading_path == "Access Policy > Reviews" for chunk in chunks)
    assert all(chunk.content.rstrip().endswith(".") for chunk in chunks)


def test_small_sections_are_merged_under_their_common_heading():
    document = make_document("## Contacts\n\n### Slack\n\nUse #security.\n\n### Email\n\nUse the alias.")

    chunks = chunk_document(document)

    assert len(chunks) == 1
    assert chunks[0].heading_path == "Access Policy > Contacts"
    assert "Use #security." in chunks[0].content
    assert "Use the alias." in chunks[0].content


def test_positions_are_sequential():
    document = make_document(f"## A\n\n{PARAGRAPH}\n\n## B\n\n{PARAGRAPH}\n\n## C\n\n{PARAGRAPH}")

    chunks = chunk_document(document)

    assert [chunk.position for chunk in chunks] == [0, 1, 2]
