from collections import defaultdict
from dataclasses import replace

from knowledge_agent.retrieval.vector_search import SearchResult

RRF_K = 60


def reciprocal_rank_fusion(rankings: list[list[SearchResult]]) -> list[SearchResult]:
    scores: dict[int, float] = defaultdict(float)
    results: dict[int, SearchResult] = {}
    for ranking in rankings:
        for rank, result in enumerate(ranking, start=1):
            scores[result.chunk_id] += 1 / (RRF_K + rank)
            results.setdefault(result.chunk_id, result)
    ordered = sorted(scores, key=scores.__getitem__, reverse=True)
    return [replace(results[chunk_id], score=scores[chunk_id]) for chunk_id in ordered]
