# knowledge-agent

A question-answering service over a company handbook. It retrieves the relevant sections,
answers with numbered citations, refuses when the sources do not contain the answer, and
streams the reply over an HTTP API. Everything runs locally with open models.

![The API streams an answer with cited sources, then refuses a question that is outside the handbook](docs/demo.gif)

The knowledge base is a slice of the public [GitLab Handbook](https://handbook.gitlab.com/)
(security and people sections): 363 documents split into 4,213 chunks.

This is the first of five stages of a portfolio project. The focus of this stage is
**measurable retrieval**: every change to the search was evaluated on the same question set
before it was adopted or rejected.

## Results

Retrieval quality on 46 hand-written questions. A hit means a retrieved chunk belongs to the
section labeled as the answer.

| Search                        | recall@1 | recall@5 | recall@10 | MRR@10 | Latency (p50) | Adopted |
|-------------------------------|---------:|---------:|----------:|-------:|--------------:|---------|
| Vector search (baseline)      |    0.783 |    0.935 |     0.978 |  0.860 |         54 ms | Baseline |
| Full-text search alone        |    0.391 |    0.565 |     0.630 |  0.464 |          7 ms | No      |
| Hybrid (vector + text, RRF)   |    0.630 |    0.891 |     0.935 |  0.731 |         47 ms | No      |
| Vector search + reranking     |    0.761 |    0.978 |     1.000 |  0.861 |        565 ms | **Yes** |

What the numbers say:

- **Hybrid search made retrieval worse.** The goal of this stage was to show hybrid search
  beating vector search, and the measurement showed the opposite. In none of the 46 questions
  did full-text search rank the right section above where vector search already had it, so
  fusing the two rankings only added noise. Ten combinations of fusion weights and candidate
  counts were tried; none beat the baseline. The question set has no queries built around
  codes or rare identifiers, which is where keyword search usually wins, so this result holds
  for this dataset rather than for hybrid search in general.
- **Reranking helps where it matters for generation.** The model receives five chunks, and
  recall@5 went from 0.935 to 0.978. It did not improve the top position (recall@1 dropped by
  one question, MRR is flat), and it costs about half a second per query. The net gain is two
  questions out of 46, so the evidence is thin; it was adopted because the cost is small next
  to generation time.

Service latency, measured by the API itself on the same 46 questions, one request at a time:

| Metric                        |   p50 |    p95 |
|-------------------------------|------:|-------:|
| Search with reranking         | 0.6 s |  0.7 s |
| Time to first token           | 1.5 s |  2.3 s |
| Total time                    | 4.7 s | 11.1 s |
| Prompt tokens                 | 1,090 |  1,634 |
| Completion tokens             |   108 |    309 |

Generation is the bottleneck: total time grows with the length of the answer, while time to
first token stays close to constant. Streaming does not shorten the total, but the reader
starts at 1.5 s instead of waiting 4.7 s.

Hardware: Apple M5, 16 GB of memory.

## Architecture

```mermaid
flowchart TD
    subgraph Ingestion
        A[Handbook Markdown files] --> B[Load and clean]
        B --> C[Chunk by headings]
        C --> D[Embed with bge-m3]
    end

    D --> DB[(Postgres with pgvector)]

    subgraph Answering
        Q["POST /ask"] --> S["Vector search, 20 candidates"]
        S --> R[Rerank with bge-reranker-v2-m3]
        R --> P[Prompt with 5 numbered sources]
        P --> G["qwen3.5:4b on Ollama"]
        G --> O["Server-Sent Events: sources, token, done"]
    end

    DB --> S

    E["Evaluation: 46 questions, recall at k and MRR"] -.-> S
    E -.-> R
```

- **Ingestion.** Markdown files are cleaned, split by headings (at most 1,500 characters,
  small sections merged, no overlap) and embedded together with their heading path. A content
  hash per document makes re-ingestion skip what did not change.
- **Retrieval.** Cosine similarity over 1,024-dimension embeddings returns 20 candidates, and
  a cross-encoder reorders them. Full-text and hybrid search remain in the code as optional
  modes (`--mode text`, `--mode hybrid`) so the comparison can be reproduced.
- **Generation.** The prompt carries the sources numbered `[1]` to `[5]`. Citations are
  extracted from the answer and checked against the sources that were actually sent; a fixed
  refusal sentence is detected and returned with no sources.
- **API.** `POST /ask` streams three event types: `sources` as soon as retrieval ends, `token`
  for each piece of text, and `done` with the cited sources, timings and token counts. Each
  request writes one JSON log line, which records the length of the question and not its text.
- **Evaluation.** The search is passed to the evaluator as a function, so every search mode
  runs through the same code and the same labels.

## Decisions

| Decision | Alternatives considered | Why |
|---|---|---|
| Postgres with pgvector | A dedicated vector database | One database for vectors, full-text search and metadata |
| Manual pipeline, no RAG framework | Starting with a framework | To understand each step before hiding it behind a framework |
| Chunks follow the document headings | Fixed-size windows with overlap | A handbook section is already a unit of meaning, and the heading path gives context |
| `bge-m3` embeddings | `nomic-embed-text`, `embeddinggemma` | Multilingual: questions in Portuguese, documents in English |
| Evaluation set written by hand | Questions generated by an LLM | Generated questions reuse the wording of the chunk and inflate the metrics |
| Expected source labeled by section title | Labeling by chunk; by document only | Survives re-chunking; by document alone, recall@5 was 0.978 and left no room to measure improvements |
| Full-text query with OR between terms | AND between terms | With AND, 33 of 46 natural-language questions returned nothing |
| Vector search kept over hybrid search | Hybrid as the default | Hybrid measured worse on every metric |
| `bge-reranker-v2-m3` in half precision | Full precision; a smaller reranker; an LLM as reranker | Same quality at 0.5 s instead of 2.5 s per query |
| Server-Sent Events for streaming | NDJSON, WebSocket | The format used by the major LLM APIs, with typed events |

## Running it

Requirements: Docker, [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com/).

```bash
cp .env.example .env                 # then set your own database password
docker compose up -d                 # Postgres 18 with pgvector
uv sync                              # Python 3.12 environment
uv run alembic upgrade head          # schema and indexes
ollama pull bge-m3
ollama pull qwen3.5:4b
bash scripts/fetch_corpus.sh         # handbook sections, pinned to one commit
uv run python scripts/ingest.py      # load, chunk, embed and store
uv run python scripts/healthcheck.py
```

The first search downloads the reranker (2.3 GB) from Hugging Face.

```bash
uv run python scripts/evaluate.py                 # default search: vector + reranking
uv run python scripts/evaluate.py --mode vector   # baseline
uv run python scripts/ask.py "What should I do if I lose my laptop?"
uv run pytest
```

Start the API and send a question:

```bash
uv run uvicorn knowledge_agent.api:app
```

```bash
uv run python scripts/ask_api.py "How do I report a security incident?"
```

The same request with `curl`, showing the raw events:

```bash
curl -N -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question": "What should I do if I lose my laptop?"}'
```

The recording at the top is generated from `docs/demo.tape` with
[VHS](https://github.com/charmbracelet/vhs).

## Limits

- The evaluation set is small. One question is worth 2.2 points of recall, and the Portuguese
  subset has 8 questions.
- Section labels were produced with LLM assistance from the expected pages, without looking at
  search results; 9 of the 46 were checked by hand against the text.
- Answer quality is not measured yet. Retrieval is evaluated; whether each statement is
  supported by the source it cites is not.
- The service was measured with one request at a time. Concurrent requests were not tested.
- Full-text search uses English stemming, so it does not work for questions in Portuguese.

## What comes next

1. RAG with measurable retrieval (this stage)
2. Evaluation of answers and observability
3. An agent with its own loop and MCP tools
4. Context engineering and memory
5. Production: reliability, cost and security
