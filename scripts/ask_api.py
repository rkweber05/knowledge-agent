import argparse
import json
from collections.abc import Iterator

import httpx

API_URL = "http://127.0.0.1:8000/ask"


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ask the running API and print the reply as it streams.")
    parser.add_argument("question")
    parser.add_argument("--url", default=API_URL)
    return parser.parse_args()


def events(response: httpx.Response) -> Iterator[tuple[str, object]]:
    name = ""
    for line in response.iter_lines():
        if line.startswith("event: "):
            name = line.removeprefix("event: ")
        elif line.startswith("data: "):
            yield name, json.loads(line.removeprefix("data: "))


def show_sources(sources: list[dict]) -> None:
    print("Sources")
    for source in sources:
        print(f"  [{source['number']}] {source['heading_path']}")
    print("\nAnswer")


def show_done(done: dict) -> None:
    cited = ", ".join(f"[{number}]" for number in done["cited"]) or "none"
    first_token = done["first_token_ms"] / 1000
    total = done["total_ms"] / 1000
    print(f"\n\nCited: {cited} | first token {first_token:.1f} s | total {total:.1f} s")


def show(name: str, data: object) -> None:
    if name == "sources":
        show_sources(data)
    elif name == "token":
        print(data["text"], end="", flush=True)
    elif name == "done":
        show_done(data)


def main() -> None:
    arguments = parse_arguments()
    request = {"question": arguments.question}
    with httpx.stream("POST", arguments.url, json=request, timeout=120) as response:
        response.raise_for_status()
        for name, data in events(response):
            show(name, data)


if __name__ == "__main__":
    main()
