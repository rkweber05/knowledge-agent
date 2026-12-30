from knowledge_agent.evaluation.dataset import EvalQuestion, ExpectedSource
from knowledge_agent.evaluation.runner import QuestionRanks, evaluate, missing_sources
from knowledge_agent.retrieval.vector_search import SearchResult

QUESTIONS = [
    EvalQuestion("q01", "paraphrase", "first question", [ExpectedSource("security/b.md", ["Reviews"])]),
    EvalQuestion("q02", "exact_term", "second question", [ExpectedSource("people/z.md", ["Leave"])]),
]
RANKING = [("security/a.md", "Reviews"), ("security/b.md", "Scope"), ("security/b.md", "Reviews")]


def result(source_path: str, section: str) -> SearchResult:
    return SearchResult(
        chunk_id=1,
        score=0.5,
        source_path=source_path,
        title="Title",
        url="https://example.test/page/",
        heading_path=f"Title > {section}",
        content="Content.",
    )


class FakeSearch:
    def __init__(self) -> None:
        self.calls: list[tuple[str, int]] = []

    async def __call__(self, question: str, k: int) -> list[SearchResult]:
        self.calls.append((question, k))
        return [result(source_path, section) for source_path, section in RANKING[:k]]


async def test_each_question_gets_its_document_rank_and_its_section_rank():
    ranks = await evaluate(FakeSearch(), QUESTIONS, depth=3)

    assert ranks == [QuestionRanks(document=2, section=3), QuestionRanks(document=None, section=None)]


async def test_search_is_asked_for_as_many_results_as_the_depth():
    search = FakeSearch()

    ranks = await evaluate(search, QUESTIONS, depth=2)

    assert search.calls == [("first question", 2), ("second question", 2)]
    assert ranks[0] == QuestionRanks(document=2, section=None)


def test_missing_sources_are_the_expected_pages_absent_from_the_database():
    stored_sources = {"security/a.md", "security/b.md"}

    assert missing_sources(QUESTIONS, stored_sources) == ["people/z.md"]
