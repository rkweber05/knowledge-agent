from pathlib import Path

from knowledge_agent.ingestion.loader import clean, load_document, page_url


def test_clean_removes_shortcode_tags_and_keeps_their_text():
    text = '{{% alert title="Note" color="primary" %}}\nRotate the key.\n{{% /alert %}}'

    assert clean(text) == "Rotate the key."


def test_clean_removes_shortcode_with_backtick_in_attribute():
    text = '{{% details summary="Press the `Report` button" %}}\nIt opens a form.\n{{% /details %}}'

    assert clean(text) == "It opens a form."


def test_clean_removes_html_tags_and_comments():
    text = '## <i class="fas fa-rocket"></i> Vision\n\n<!-- internal note -->\nFirst<br>Second'

    assert clean(text) == "##  Vision\n\nFirst\nSecond"


def test_clean_removes_attributes_from_headings():
    text = "## Package Signing{#package-signing}\n\n### Trust cautiously {.principle #trust}\n\nBody."

    assert clean(text) == "## Package Signing\n\n### Trust cautiously\n\nBody."


def test_clean_keeps_braces_outside_headings_and_inside_code():
    text = "Returns `{.status}` on success.\n\n```\n## Title {#anchor}\n```"

    assert clean(text) == text


def test_clean_keeps_angle_brackets_inside_code():
    text = "Name it `FY<yy>-Q<x>`.\n\n```\nop run --env-file=<path>\n```"

    assert clean(text) == text


def test_clean_keeps_autolinks():
    text = "See <https://example.test/policy> for details."

    assert clean(text) == text


def test_page_url_for_regular_page_and_index():
    assert page_url(Path("content/handbook/security/policy.md")) == (
        "https://handbook.gitlab.com/handbook/security/policy/"
    )
    assert page_url(Path("content/handbook/security/_index.md")) == (
        "https://handbook.gitlab.com/handbook/security/"
    )


def test_load_document_reads_title_and_section(tmp_path):
    path = tmp_path / "content" / "handbook" / "security" / "policy.md"
    path.parent.mkdir(parents=True)
    path.write_text("---\ntitle: Access Policy\n---\n\n" + "Access is reviewed quarterly. " * 10)

    document = load_document(path, tmp_path)

    assert document.title == "Access Policy"
    assert document.section == "security"
    assert document.source_path == "content/handbook/security/policy.md"


def test_load_document_skips_page_with_little_content(tmp_path):
    path = tmp_path / "content" / "handbook" / "security" / "stub.md"
    path.parent.mkdir(parents=True)
    path.write_text("---\ntitle: Stub\n---\n\nMoved.")

    assert load_document(path, tmp_path) is None
