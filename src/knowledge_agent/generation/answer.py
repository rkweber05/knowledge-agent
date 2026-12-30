import re
from dataclasses import dataclass

from knowledge_agent.generation.prompt import REFUSAL
from knowledge_agent.retrieval.vector_search import SearchResult

CITATION = re.compile(r"\[(\d+)\]")
REFUSAL_MARKER = REFUSAL.rstrip(".").lower()


@dataclass(frozen=True)
class Source:
    number: int
    heading_path: str
    url: str


@dataclass(frozen=True)
class Answer:
    text: str
    refused: bool
    sources: list[Source]


def is_refusal(text: str) -> bool:
    return REFUSAL_MARKER in text.lower()


def cited_numbers(text: str, source_count: int) -> list[int]:
    numbers = {int(number) for number in CITATION.findall(text)}
    return sorted(number for number in numbers if 1 <= number <= source_count)


def numbered_sources(results: list[SearchResult]) -> list[Source]:
    return [
        Source(number, result.heading_path, result.url)
        for number, result in enumerate(results, start=1)
    ]


def cited_sources(text: str, results: list[SearchResult]) -> list[Source]:
    return [
        Source(number, results[number - 1].heading_path, results[number - 1].url)
        for number in cited_numbers(text, len(results))
    ]


def build_answer(text: str, results: list[SearchResult]) -> Answer:
    if is_refusal(text):
        return Answer(text=text, refused=True, sources=[])
    return Answer(text=text, refused=False, sources=cited_sources(text, results))
