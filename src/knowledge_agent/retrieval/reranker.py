from dataclasses import replace
from functools import cache
from typing import Protocol

from knowledge_agent.retrieval.vector_search import SearchResult

MAX_TOKENS = 512
BATCH_SIZE = 8


class Scorer(Protocol):
    def predict(self, pairs: list[tuple[str, str]], batch_size: int) -> list[float]: ...


@cache
def load_reranker(model: str) -> Scorer:
    # Imported here because loading torch takes seconds and only the rerank mode needs it.
    import torch
    from sentence_transformers import CrossEncoder

    return CrossEncoder(model, max_length=MAX_TOKENS, model_kwargs={"torch_dtype": torch.float16})


def passage(result: SearchResult) -> str:
    return f"{result.heading_path}\n\n{result.content}"


def rerank(scorer: Scorer, question: str, results: list[SearchResult]) -> list[SearchResult]:
    pairs = [(question, passage(result)) for result in results]
    scores = scorer.predict(pairs, batch_size=BATCH_SIZE)
    scored = [replace(result, score=float(score)) for result, score in zip(results, scores, strict=True)]
    return sorted(scored, key=lambda result: result.score, reverse=True)
