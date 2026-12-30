import argparse
import asyncio
from collections import defaultdict
from pathlib import Path

from ollama import AsyncClient

from knowledge_agent.config import Settings
from knowledge_agent.db import connect
from knowledge_agent.evaluation.dataset import EvalQuestion, load_questions
from knowledge_agent.evaluation.metrics import Rank, mean_reciprocal_rank, recall_at_k
from knowledge_agent.evaluation.runner import QuestionRanks, evaluate, missing_sources
from knowledge_agent.ingestion.store import stored_hashes
from knowledge_agent.retrieval.search import SEARCH_MODES, build_search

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


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate a search on the question dataset.")
    parser.add_argument("--mode", choices=SEARCH_MODES, default="vector")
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
        search = build_search(arguments.mode, connection, client, settings.embedding_model)
        ranks = await evaluate(search, questions, DEPTH)
    finally:
        await connection.close()
    show_metrics("document", questions, [rank.document for rank in ranks])
    show_metrics("section", questions, [rank.section for rank in ranks])
    show_misses(questions, ranks)


if __name__ == "__main__":
    asyncio.run(main())
