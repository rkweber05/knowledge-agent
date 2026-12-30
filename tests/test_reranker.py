from knowledge_agent.retrieval.reranker import rerank
from knowledge_agent.retrieval.vector_search import SearchResult


def result(chunk_id: int, content: str) -> SearchResult:
    return SearchResult(
        chunk_id=chunk_id,
        score=1 / chunk_id,
        source_path="content/handbook/security/page.md",
        title="Page",
        url="https://example.test/security/page/",
        heading_path=f"Page > Section {chunk_id}",
        content=content,
    )


class KeywordScorer:
    def __init__(self) -> None:
        self.pairs: list[tuple[str, str]] = []

    def predict(self, pairs: list[tuple[str, str]], batch_size: int) -> list[float]:
        self.pairs = pairs
        return [float(passage.count("laptop")) for _, passage in pairs]


RESULTS = [result(1, "About badges."), result(2, "Report a lost laptop."), result(3, "Laptop: lock the laptop.")]


def test_results_are_ordered_by_the_score_of_the_scorer():
    ranked = rerank(KeywordScorer(), "lost laptop", RESULTS)

    assert [item.chunk_id for item in ranked] == [2, 3, 1]


def test_score_of_the_search_is_replaced_by_the_score_of_the_scorer():
    ranked = rerank(KeywordScorer(), "lost laptop", RESULTS)

    assert [item.score for item in ranked] == [1.0, 1.0, 0.0]


def test_scorer_reads_the_question_with_the_heading_path_and_the_content():
    scorer = KeywordScorer()

    rerank(scorer, "lost laptop", RESULTS[:1])

    assert scorer.pairs == [("lost laptop", "Page > Section 1\n\nAbout badges.")]
