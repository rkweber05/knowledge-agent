import argparse
import asyncio
import statistics
import time
from collections import defaultdict
from pathlib import Path

from ollama import AsyncClient

from knowledge_agent.config import Settings
from knowledge_agent.db import connect
from knowledge_agent.evaluation.dataset import EvalQuestion, load_questions
from knowledge_agent.evaluation.metrics import Rank, mean_reciprocal_rank, recall_at_k
from knowledge_agent.evaluation.runner import QuestionRanks, evaluate, missing_sources
from knowledge_agent.ingestion.store import stored_hashes
from knowledge_agent.retrieval.search import DEFAULT_MODE, SEARCH_MODES, Search, build_search
from knowledge_agent.retrieval.vector_search import SearchResult

QUESTIONS_PATH = Path(__file__).parent.parent / "evals" / "questions.jsonl"
CUTOFFS = (1, 3, 5, 10)
DEPTH = max(CUTOFFS)
MISS_CUTOFF = 5


def metrics_row(label: str, ranks: list[Rank]) -> str:
    recalls = "".join(f"{recall_at_k(ranks, k):>10.3f}" for k in CUTOFFS)
    return f"{label:<12}{len(ranks):>4}{recalls}{mean_reciprocal_rank(ranks):>10.3f}"


def ranks_by_type(questions: list[EvalQuestion], ranks: list[Rank]) -> dict[str, list[Rank]]:
    grouped: dict[str, list[Rank]] = defaultdict(list)
    for question, rank in zip(questions, ranks, strict=True):
        grouped[question.type].append(rank)
    return grouped


def show_metrics(level: str, questions: list[EvalQuestion], ranks: list[Rank]) -> None:
    columns = "".join(f"{f'recall@{k}':>10}" for k in CUTOFFS)
    print(f"\n{level:<12}{'n':>4}{columns}{f'MRR@{DEPTH}':>10}")
    print(metrics_row("all", ranks))
    for question_type, type_ranks in sorted(ranks_by_type(questions, ranks).items()):
        print(metrics_row(question_type, type_ranks))


def position(rank: Rank) -> str:
    return f"rank {rank}" if rank else "not found"


def show_misses(questions: list[EvalQuestion], ranks: list[QuestionRanks]) -> None:
    print(f"\nExpected section outside the first {MISS_CUTOFF} (document, section):")
    for question, rank in zip(questions, ranks, strict=True):
        if rank.section is not None and rank.section <= MISS_CUTOFF:
            continue
        print(f"  {question.id}  {position(rank.document):<9}  {position(rank.section):<9}  {question.question}")


def timed(search: Search, durations: list[float]) -> Search:
    async def timed_search(question: str, k: int) -> list[SearchResult]:
        start = time.perf_counter()
        results = await search(question, k)
        durations.append(time.perf_counter() - start)
        return results

    return timed_search


def show_latency(durations: list[float]) -> None:
    p95 = statistics.quantiles(durations, n=20, method="inclusive")[-1]
    print(f"\nSearch latency per question: p50 {statistics.median(durations) * 1000:.0f} ms, p95 {p95 * 1000:.0f} ms")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate a search on the question dataset.")
    parser.add_argument("--mode", choices=SEARCH_MODES, default=DEFAULT_MODE)
    return parser.parse_args()


async def main() -> None:
    arguments = parse_arguments()
    settings = Settings()
    questions = load_questions(QUESTIONS_PATH)
    client = AsyncClient(host=settings.ollama_host)
    connection = await connect(settings)
    try:
        missing = missing_sources(questions, set(await stored_hashes(connection)))
        if missing:
            raise SystemExit(f"Expected sources missing from the database: {missing}")
        search = build_search(arguments.mode, connection, client, settings)
        await search("warm up", 1)
        durations: list[float] = []
        ranks = await evaluate(timed(search, durations), questions, DEPTH)
    finally:
        await connection.close()
    show_metrics("document", questions, [rank.document for rank in ranks])
    show_metrics("section", questions, [rank.section for rank in ranks])
    show_misses(questions, ranks)
    show_latency(durations)


if __name__ == "__main__":
    asyncio.run(main())
