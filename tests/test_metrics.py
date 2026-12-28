import pytest

from knowledge_agent.evaluation.metrics import first_hit_rank, mean_reciprocal_rank, recall_at_k

RETRIEVED = ["security/a.md", "security/b.md", "security/b.md", "people/c.md"]


def test_rank_is_the_position_of_the_first_expected_source():
    assert first_hit_rank(RETRIEVED, ["security/b.md"]) == 2


def test_any_of_the_expected_sources_counts_as_a_hit():
    assert first_hit_rank(RETRIEVED, ["people/z.md", "people/c.md"]) == 4


def test_rank_is_none_when_no_expected_source_was_retrieved():
    assert first_hit_rank(RETRIEVED, ["people/z.md"]) is None


def test_recall_at_k_is_the_share_of_questions_with_a_hit_in_the_first_k():
    ranks = [1, 3, None, 6]

    assert recall_at_k(ranks, k=1) == 0.25
    assert recall_at_k(ranks, k=3) == 0.5
    assert recall_at_k(ranks, k=10) == 0.75


def test_mean_reciprocal_rank_averages_one_over_the_rank_and_counts_misses_as_zero():
    ranks = [1, 2, None, 4]

    assert mean_reciprocal_rank(ranks) == pytest.approx((1 + 0.5 + 0 + 0.25) / 4)
