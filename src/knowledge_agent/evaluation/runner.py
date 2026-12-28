from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from knowledge_agent.evaluation.dataset import EvalQuestion
from knowledge_agent.evaluation.matching import matches_document, matches_section
from knowledge_agent.evaluation.metrics import Rank, first_hit_rank
from knowledge_agent.retrieval.vector_search import SearchResult

Search = Callable[[str, int], Awaitable[list[SearchResult]]]


@dataclass(frozen=True)
class QuestionRanks:
    document: Rank
    section: Rank


def missing_sources(questions: list[EvalQuestion], stored_sources: set[str]) -> list[str]:
    expected = {source.path for question in questions for source in question.expected_sources}
    return sorted(expected - stored_sources)


async def question_ranks(search: Search, question: EvalQuestion, depth: int) -> QuestionRanks:
    results = await search(question.question, depth)
    return QuestionRanks(
        document=first_hit_rank([matches_document(result, question) for result in results]),
        section=first_hit_rank([matches_section(result, question) for result in results]),
    )


async def evaluate(search: Search, questions: list[EvalQuestion], depth: int) -> list[QuestionRanks]:
    return [await question_ranks(search, question, depth) for question in questions]
