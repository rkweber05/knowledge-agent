import re
from dataclasses import dataclass

from knowledge_agent.ingestion.loader import SourceDocument

MAX_CHUNK_LENGTH = 1500
MIN_CHUNK_LENGTH = 200
SEPARATORS = ("\n\n", "\n", " ")

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
CODE_FENCE = re.compile(r"^\s*(```|~~~)")

HeadingPath = tuple[str, ...]


@dataclass(frozen=True)
class Section:
    path: HeadingPath
    content: str


@dataclass(frozen=True)
class Chunk:
    position: int
    heading_path: str
    content: str


def split_sections(document: SourceDocument) -> list[Section]:
    sections: list[Section] = []
    headings: dict[int, str] = {}
    lines: list[str] = []
    in_code = False

    for line in document.content.splitlines():
        if CODE_FENCE.match(line):
            in_code = not in_code
        heading = None if in_code else HEADING.match(line)
        if heading:
            sections.append(build_section(document.title, headings, lines))
            headings = nest_heading(headings, len(heading.group(1)), heading.group(2))
            lines = []
        lines.append(line)

    sections.append(build_section(document.title, headings, lines))
    return [section for section in sections if section.content]


def nest_heading(headings: dict[int, str], level: int, title: str) -> dict[int, str]:
    parents = {depth: name for depth, name in headings.items() if depth < level}
    return {**parents, level: title}


def build_section(title: str, headings: dict[int, str], lines: list[str]) -> Section:
    path = (title, *(headings[level] for level in sorted(headings)))
    return Section(path=path, content="\n".join(lines).strip())


def split_text(text: str, separators: tuple[str, ...] = SEPARATORS) -> list[str]:
    if len(text) <= MAX_CHUNK_LENGTH:
        return [text]
    if not separators:
        return [text[start : start + MAX_CHUNK_LENGTH] for start in range(0, len(text), MAX_CHUNK_LENGTH)]

    separator, *finer = separators
    pieces: list[str] = []
    for part in text.split(separator):
        if len(part) > MAX_CHUNK_LENGTH:
            pieces.extend(split_text(part, tuple(finer)))
        elif pieces and len(pieces[-1]) + len(separator) + len(part) <= MAX_CHUNK_LENGTH:
            pieces[-1] += separator + part
        else:
            pieces.append(part)
    return [piece for piece in pieces if piece.strip()]


def common_path(first: HeadingPath, second: HeadingPath) -> HeadingPath:
    shared = []
    for left, right in zip(first, second):
        if left != right:
            break
        shared.append(left)
    return tuple(shared)


def fits_together(first: Section, second: Section) -> bool:
    is_small = min(len(first.content), len(second.content)) < MIN_CHUNK_LENGTH
    return is_small and len(first.content) + 2 + len(second.content) <= MAX_CHUNK_LENGTH


def merge_small(sections: list[Section]) -> list[Section]:
    merged: list[Section] = []
    for section in sections:
        if merged and fits_together(merged[-1], section):
            previous = merged.pop()
            section = Section(
                path=common_path(previous.path, section.path),
                content=f"{previous.content}\n\n{section.content}",
            )
        merged.append(section)
    return merged


def chunk_document(document: SourceDocument) -> list[Chunk]:
    pieces = [
        Section(path=section.path, content=text)
        for section in split_sections(document)
        for text in split_text(section.content)
    ]
    return [
        Chunk(position=position, heading_path=" > ".join(piece.path), content=piece.content)
        for position, piece in enumerate(merge_small(pieces))
    ]
