import re

from knowledge_agent.evaluation.dataset import EvalQuestion, ExpectedSource
from knowledge_agent.retrieval.vector_search import SearchResult

HEADING_LINE = re.compile(r"^#{1,6} (.+?)\s*$", re.M)


def chunk_headings(result: SearchResult) -> set[str]:
    title, *sections = result.heading_path.split(" > ")
    return {*(sections or [title]), *HEADING_LINE.findall(result.content)}


def in_document(result: SearchResult, source: ExpectedSource) -> bool:
    return result.source_path == source.path


def in_section(result: SearchResult, source: ExpectedSource) -> bool:
    if not in_document(result, source):
        return False
    return not chunk_headings(result).isdisjoint(source.sections)


def matches_document(result: SearchResult, question: EvalQuestion) -> bool:
    return any(in_document(result, source) for source in question.expected_sources)


def matches_section(result: SearchResult, question: EvalQuestion) -> bool:
    return any(in_section(result, source) for source in question.expected_sources)
