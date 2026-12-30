from types import SimpleNamespace

from knowledge_agent.generation.generator import OPTIONS, generate_answer, stream_answer
from knowledge_agent.generation.prompt import build_messages
from knowledge_agent.retrieval.vector_search import SearchResult

QUESTION = "How do I report a security incident?"
RESULTS = [
    SearchResult(
        chunk_id=1,
        score=0.7,
        source_path="content/handbook/security/incident-response.md",
        title="Incident Response",
        url="https://example.test/security/incident-response/",
        heading_path="Incident Response > Reporting",
        content="Page the on-call engineer.",
    )
]


class FakeClient:
    def __init__(self, content: str) -> None:
        self.content = content
        self.calls: list[dict] = []

    async def chat(self, **arguments) -> SimpleNamespace:
        self.calls.append(arguments)
        return SimpleNamespace(message=SimpleNamespace(content=self.content))


async def test_answer_is_the_model_reply_without_surrounding_whitespace():
    client = FakeClient("\nPage the on-call engineer [1].\n")

    answer = await generate_answer(client, "fake-model", QUESTION, RESULTS)

    assert answer == "Page the on-call engineer [1]."


async def test_model_receives_the_prompt_with_thinking_off():
    client = FakeClient("Page the on-call engineer [1].")

    await generate_answer(client, "fake-model", QUESTION, RESULTS)

    assert client.calls == [
        {
            "model": "fake-model",
            "messages": build_messages(QUESTION, RESULTS),
            "think": False,
            "options": OPTIONS,
        }
    ]


class FakeStreamClient:
    def __init__(self, pieces: list[str]) -> None:
        self.pieces = pieces
        self.calls: list[dict] = []

    async def chat(self, **arguments):
        self.calls.append(arguments)
        return self.chunks()

    async def chunks(self):
        for piece in self.pieces:
            yield SimpleNamespace(message=SimpleNamespace(content=piece))


async def test_stream_yields_the_chunks_of_the_model_in_order():
    client = FakeStreamClient(["Page the ", "on-call engineer [1]."])

    chunks = [chunk async for chunk in stream_answer(client, "fake-model", QUESTION, RESULTS)]

    assert [chunk.message.content for chunk in chunks] == ["Page the ", "on-call engineer [1]."]


async def test_stream_asks_the_model_for_a_streamed_reply():
    client = FakeStreamClient(["Page the on-call engineer [1]."])

    [chunk async for chunk in stream_answer(client, "fake-model", QUESTION, RESULTS)]

    assert client.calls[0]["stream"] is True
    assert client.calls[0]["think"] is False
