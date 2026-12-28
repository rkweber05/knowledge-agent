Rank = int | None


def first_hit_rank(retrieved_sources: list[str], expected_sources: list[str]) -> Rank:
    for rank, source in enumerate(retrieved_sources, start=1):
        if source in expected_sources:
            return rank
    return None


def recall_at_k(ranks: list[Rank], k: int) -> float:
    hits = [rank for rank in ranks if rank is not None and rank <= k]
    return len(hits) / len(ranks)


def mean_reciprocal_rank(ranks: list[Rank]) -> float:
    reciprocal_ranks = [1 / rank for rank in ranks if rank is not None]
    return sum(reciprocal_ranks) / len(ranks)
