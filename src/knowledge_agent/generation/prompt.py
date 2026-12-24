from knowledge_agent.retrieval.vector_search import SearchResult

Message = dict[str, str]

REFUSAL = "I could not find this in the handbook."

SYSTEM_PROMPT = f"""You answer questions about the GitLab Handbook using only the numbered sources provided.
Rules:
- Use only information from the sources. Do not use prior knowledge.
- After each statement, cite the source number in brackets, like [1] or [2].
- If the sources do not contain the answer, reply exactly: {REFUSAL}
- Answer in the same language as the question. Be concise."""


def format_source(number: int, result: SearchResult) -> str:
    return f"[{number}] {result.heading_path}\n{result.content}"


def format_sources(results: list[SearchResult]) -> str:
    sources = [format_source(number, result) for number, result in enumerate(results, start=1)]
    return "\n\n".join(sources)


def build_messages(question: str, results: list[SearchResult]) -> list[Message]:
    user_prompt = f"Sources:\n\n{format_sources(results)}\n\nQuestion: {question}"
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
