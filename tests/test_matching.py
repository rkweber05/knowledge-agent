from knowledge_agent.evaluation.dataset import EvalQuestion, ExpectedSource
from knowledge_agent.evaluation.matching import matches_document, matches_section
from knowledge_agent.retrieval.vector_search import SearchResult

PAGE = "content/handbook/security/access.md"
QUESTION = EvalQuestion(
    id="q01",
    type="paraphrase",
    question="Who reviews access?",
    expected_sources=[ExpectedSource(path=PAGE, sections=["Access Reviews"])],
)


def result(heading_path: str, content: str = "Text.", source_path: str = PAGE) -> SearchResult:
    return SearchResult(
        chunk_id=1,
        score=0.5,
        source_path=source_path,
        title="Access Policy",
        url="https://example.test/security/access/",
        heading_path=heading_path,
        content=content,
    )


def test_any_chunk_of_the_expected_page_matches_the_document():
    assert matches_document(result("Access Policy > Scope"), QUESTION)
    assert not matches_document(result("Access Policy", source_path="other.md"), QUESTION)


def test_chunk_whose_own_heading_is_the_section_matches_the_section():
    assert matches_section(result("Access Policy > Procedure > Access Reviews"), QUESTION)


def test_merged_chunk_matches_when_the_section_heading_is_inside_its_content():
    merged = result("Access Policy", "## Scope\n\nAll systems.\n\n### Access Reviews\n\nEvery quarter.")

    assert matches_section(merged, QUESTION)


def test_other_section_of_the_expected_page_does_not_match_the_section():
    assert not matches_section(result("Access Policy > Scope", "## Scope\n\nAll systems."), QUESTION)


def test_chunk_of_a_subsection_matches_its_parent_section():
    subsection = result("Access Policy > Access Reviews > Exceptions", "#### Exceptions\n\nNone.")

    assert matches_section(subsection, QUESTION)


def test_page_title_as_section_matches_only_the_chunk_before_the_first_heading():
    question = EvalQuestion("q02", "paraphrase", "What is this?", [ExpectedSource(PAGE, ["Access Policy"])])

    assert matches_section(result("Access Policy"), question)
    assert not matches_section(result("Access Policy > Scope", "## Scope\n\nAll systems."), question)


def test_section_with_the_same_name_in_another_page_does_not_match():
    other_page = result("Other Policy > Access Reviews", source_path="other.md")

    assert not matches_section(other_page, QUESTION)
