from types import SimpleNamespace

from knowledge_agent.request_metrics import RequestMetrics


def chunk(content: str, done: bool = False, **counts) -> SimpleNamespace:
    return SimpleNamespace(message=SimpleNamespace(content=content), done=done, **counts)


def test_first_token_time_is_set_by_the_first_chunk_with_text_only():
    metrics = RequestMetrics()

    metrics.read_chunk(chunk(""))
    assert metrics.first_token_ms is None

    metrics.read_chunk(chunk("Hello"))
    first = metrics.first_token_ms
    metrics.read_chunk(chunk(" world"))

    assert first is not None
    assert metrics.first_token_ms == first


def test_token_counts_come_from_the_last_chunk():
    metrics = RequestMetrics()

    metrics.read_chunk(chunk("Hello"))
    metrics.read_chunk(chunk("", done=True, prompt_eval_count=900, eval_count=12))

    assert (metrics.prompt_tokens, metrics.completion_tokens) == (900, 12)


def test_finish_reports_the_times_in_order():
    metrics = RequestMetrics()
    metrics.mark_search()
    metrics.read_chunk(chunk("Hello"))

    report = metrics.finish()

    assert 0 <= report["search_ms"] <= report["first_token_ms"] <= report["total_ms"]
    assert set(report) == {"search_ms", "first_token_ms", "total_ms", "prompt_tokens", "completion_tokens"}
