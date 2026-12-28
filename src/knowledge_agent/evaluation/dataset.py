import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ExpectedSource:
    path: str
    sections: list[str]


@dataclass(frozen=True)
class EvalQuestion:
    id: str
    type: str
    question: str
    expected_sources: list[ExpectedSource]


def parse_question(line: str) -> EvalQuestion:
    data = json.loads(line)
    sources = [ExpectedSource(**source) for source in data.pop("expected_sources")]
    return EvalQuestion(**data, expected_sources=sources)


def load_questions(path: Path) -> list[EvalQuestion]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [parse_question(line) for line in lines if line.strip()]
