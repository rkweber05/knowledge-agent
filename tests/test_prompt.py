from knowledge_agent.generation.prompt import REFUSAL, SYSTEM_PROMPT, build_messages
from knowledge_agent.retrieval.vector_search import SearchResult

QUESTION = "How do I report a security incident?"


def result(heading_path: str, content: str) -> SearchResult:
    return SearchResult(
        chunk_id=1,
        score=0.7,
        source_path="content/handbook/security/incident-response.md",
        title="Incident Response",
        url="https://example.test/security/incident-response/",
        heading_path=heading_path,
        content=content,
    )


RESULTS = [
    result("Incident Response > Reporting", "Page the on-call engineer."),
    result("Incident Response > Severity", "S1 is the highest severity."),
]


def test_messages_are_the_system_rules_followed_by_the_user_prompt():
    messages = build_messages(QUESTION, RESULTS)

    assert [message["role"] for message in messages] == ["system", "user"]
    assert messages[0]["content"] == SYSTEM_PROMPT


def test_sources_are_numbered_from_one_in_search_order():
    user_prompt = build_messages(QUESTION, RESULTS)[1]["content"]

    assert "[1] Incident Response > Reporting\nPage the on-call engineer." in user_prompt
    assert "[2] Incident Response > Severity\nS1 is the highest severity." in user_prompt
    assert user_prompt.index("[1]") < user_prompt.index("[2]")


def test_question_comes_after_the_sources():
    user_prompt = build_messages(QUESTION, RESULTS)[1]["content"]

    assert user_prompt.endswith(f"Question: {QUESTION}")


def test_system_prompt_carries_the_refusal_sentence():
    assert REFUSAL in SYSTEM_PROMPT
