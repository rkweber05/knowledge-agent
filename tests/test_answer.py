from knowledge_agent.generation.answer import Source, build_answer, numbered_sources
from knowledge_agent.generation.prompt import REFUSAL
from knowledge_agent.retrieval.vector_search import SearchResult


def result(name: str) -> SearchResult:
    return SearchResult(
        chunk_id=1,
        score=0.7,
        source_path=f"content/handbook/security/{name}.md",
        title="Incident Response",
        url=f"https://example.test/security/{name}/",
        heading_path=f"Incident Response > {name}",
        content=f"Content about {name}.",
    )


RESULTS = [result("reporting"), result("severity"), result("contacts")]
REPORTING = Source(1, "Incident Response > reporting", "https://example.test/security/reporting/")
CONTACTS = Source(3, "Incident Response > contacts", "https://example.test/security/contacts/")


def test_sources_are_the_cited_ones_once_each_in_number_order():
    answer = build_answer("Call the hotline [3]. Page on-call [1]. Then wait [3].", RESULTS)

    assert answer.refused is False
    assert answer.sources == [REPORTING, CONTACTS]


def test_citation_of_a_source_that_does_not_exist_is_ignored():
    answer = build_answer("Page on-call [1]. Escalate [7]. Never [0].", RESULTS)

    assert answer.sources == [REPORTING]


def test_refusal_has_no_sources():
    answer = build_answer(REFUSAL, RESULTS)

    assert answer.refused is True
    assert answer.sources == []


def test_refusal_is_detected_despite_case_and_extra_text():
    answer = build_answer("i could not find this in the handbook [1]", RESULTS)

    assert answer.refused is True
    assert answer.sources == []


def test_answer_without_citations_is_not_a_refusal():
    answer = build_answer("Page the on-call engineer.", RESULTS)

    assert answer.refused is False
    assert answer.sources == []


def test_numbered_sources_follow_the_order_of_the_results():
    sources = numbered_sources([result("incident"), result("laptop")])

    assert [(source.number, source.heading_path) for source in sources] == [
        (1, result("incident").heading_path),
        (2, result("laptop").heading_path),
    ]
