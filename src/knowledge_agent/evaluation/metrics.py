Rank = int | None


def first_hit_rank(hits: list[bool]) -> Rank:
    for rank, hit in enumerate(hits, start=1):
        if hit:
            return rank
    return None


def recall_at_k(ranks: list[Rank], k: int) -> float:
    hits = [rank for rank in ranks if rank is not None and rank <= k]
    return len(hits) / len(ranks)


def mean_reciprocal_rank(ranks: list[Rank]) -> float:
    reciprocal_ranks = [1 / rank for rank in ranks if rank is not None]
    return sum(reciprocal_ranks) / len(ranks)
