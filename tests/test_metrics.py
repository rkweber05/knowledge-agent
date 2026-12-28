import pytest

from knowledge_agent.evaluation.metrics import first_hit_rank, mean_reciprocal_rank, recall_at_k


def test_rank_is_the_position_of_the_first_hit():
    assert first_hit_rank([False, True, True, False]) == 2


def test_rank_is_none_when_nothing_hit():
    assert first_hit_rank([False, False]) is None


def test_recall_at_k_is_the_share_of_questions_with_a_hit_in_the_first_k():
    ranks = [1, 3, None, 6]

    assert recall_at_k(ranks, k=1) == 0.25
    assert recall_at_k(ranks, k=3) == 0.5
    assert recall_at_k(ranks, k=10) == 0.75


def test_mean_reciprocal_rank_averages_one_over_the_rank_and_counts_misses_as_zero():
    ranks = [1, 2, None, 4]

    assert mean_reciprocal_rank(ranks) == pytest.approx((1 + 0.5 + 0 + 0.25) / 4)
