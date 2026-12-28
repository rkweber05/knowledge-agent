from knowledge_agent.evaluation.dataset import EvalQuestion
from knowledge_agent.evaluation.runner import evaluate, missing_sources
from knowledge_agent.retrieval.vector_search import SearchResult

QUESTIONS = [
    EvalQuestion("q01", "paraphrase", "first question", ["security/b.md"]),
    EvalQuestion("q02", "exact_term", "second question", ["people/z.md"]),
]
RANKING = ["security/a.md", "security/b.md", "people/c.md"]


def result(source_path: str) -> SearchResult:
    return SearchResult(
        score=0.5,
        source_path=source_path,
        title="Title",
        url="https://example.test/page/",
        heading_path="Title > Section",
        content="Content.",
    )


class FakeSearch:
    def __init__(self) -> None:
        self.calls: list[tuple[str, int]] = []

    async def __call__(self, question: str, k: int) -> list[SearchResult]:
        self.calls.append((question, k))
        return [result(source_path) for source_path in RANKING[:k]]


async def test_each_question_gets_the_rank_of_its_first_expected_source():
    ranks = await evaluate(FakeSearch(), QUESTIONS, depth=3)

    assert ranks == [2, None]


async def test_search_is_asked_for_as_many_results_as_the_depth():
    search = FakeSearch()

    ranks = await evaluate(search, QUESTIONS, depth=1)

    assert search.calls == [("first question", 1), ("second question", 1)]
    assert ranks == [None, None]


def test_missing_sources_are_the_expected_ones_absent_from_the_database():
    stored_sources = {"security/a.md", "security/b.md"}

    assert missing_sources(QUESTIONS, stored_sources) == ["people/z.md"]
