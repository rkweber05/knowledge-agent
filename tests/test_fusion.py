import pytest

from knowledge_agent.retrieval.fusion import RRF_K, reciprocal_rank_fusion
from knowledge_agent.retrieval.vector_search import SearchResult


def result(chunk_id: int, score: float = 0.5) -> SearchResult:
    return SearchResult(
        chunk_id=chunk_id,
        score=score,
        source_path="content/handbook/security/page.md",
        title="Page",
        url="https://example.test/security/page/",
        heading_path=f"Page > Section {chunk_id}",
        content=f"Content {chunk_id}.",
    )


def test_chunk_found_by_both_searches_beats_the_first_of_a_single_search():
    vector_ranking = [result(1), result(2)]
    text_ranking = [result(2), result(3)]

    fused = reciprocal_rank_fusion([vector_ranking, text_ranking])

    assert [item.chunk_id for item in fused] == [2, 1, 3]


def test_score_is_the_sum_of_one_over_k_plus_rank():
    fused = reciprocal_rank_fusion([[result(1), result(2)], [result(2)]])

    assert fused[0].score == pytest.approx(1 / (RRF_K + 2) + 1 / (RRF_K + 1))
    assert fused[1].score == pytest.approx(1 / (RRF_K + 1))


def test_tie_keeps_the_order_of_the_first_ranking():
    fused = reciprocal_rank_fusion([[result(1)], [result(2)]])

    assert [item.chunk_id for item in fused] == [1, 2]


def test_fused_result_keeps_the_fields_of_the_chunk():
    fused = reciprocal_rank_fusion([[result(7, score=0.9)]])

    assert fused[0].heading_path == "Page > Section 7"
    assert fused[0].content == "Content 7."
