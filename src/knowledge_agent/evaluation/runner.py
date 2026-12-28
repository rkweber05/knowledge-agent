from collections.abc import Awaitable, Callable

from knowledge_agent.evaluation.dataset import EvalQuestion
from knowledge_agent.evaluation.metrics import Rank, first_hit_rank
from knowledge_agent.retrieval.vector_search import SearchResult

Search = Callable[[str, int], Awaitable[list[SearchResult]]]


def missing_sources(questions: list[EvalQuestion], stored_sources: set[str]) -> list[str]:
    expected = {source for question in questions for source in question.expected_sources}
    return sorted(expected - stored_sources)


async def question_rank(search: Search, question: EvalQuestion, depth: int) -> Rank:
    results = await search(question.question, depth)
    retrieved_sources = [result.source_path for result in results]
    return first_hit_rank(retrieved_sources, question.expected_sources)


async def evaluate(search: Search, questions: list[EvalQuestion], depth: int) -> list[Rank]:
    return [await question_rank(search, question, depth) for question in questions]
