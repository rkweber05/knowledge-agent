import json
import logging
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime

from ollama import ChatResponse

logger = logging.getLogger("knowledge_agent.requests")


@dataclass
class RequestMetrics:
    started: float = field(default_factory=time.perf_counter)
    search_ms: int | None = None
    first_token_ms: int | None = None
    total_ms: int | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None

    def elapsed_ms(self) -> int:
        return round((time.perf_counter() - self.started) * 1000)

    def mark_search(self) -> None:
        self.search_ms = self.elapsed_ms()

    def read_chunk(self, chunk: ChatResponse) -> None:
        if chunk.message.content and self.first_token_ms is None:
            self.first_token_ms = self.elapsed_ms()
        if chunk.done:
            self.prompt_tokens = chunk.prompt_eval_count
            self.completion_tokens = chunk.eval_count

    def finish(self) -> dict:
        self.total_ms = self.elapsed_ms()
        return {
            "search_ms": self.search_ms,
            "first_token_ms": self.first_token_ms,
            "total_ms": self.total_ms,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
        }


def configure_request_log() -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def log_request(fields: dict) -> None:
    time_now = datetime.now(UTC).isoformat(timespec="seconds")
    logger.info(json.dumps({"time": time_now, "event": "ask", **fields}))
