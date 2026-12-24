import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import frontmatter

SITE_URL = "https://handbook.gitlab.com"
MIN_CONTENT_LENGTH = 200
EXCLUDED_DIRECTORY = "readmes"

CODE = re.compile(r"(```.*?```|`[^`\n]+`)", re.S)
SHORTCODE = re.compile(r"\{\{[<%].*?[%>]\}\}", re.S)
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
LINE_BREAK = re.compile(r"<br\s*/?>", re.I)
HTML_TAG = re.compile(r"</?[a-zA-Z][a-zA-Z0-9]*(\s[^>]*)?/?>")
HEADING_ATTRIBUTES = re.compile(r"^(#{1,6} .*?)[ \t]*\{[.#][^}\n]*\}[ \t]*$", re.M)
BLANK_LINES = re.compile(r"\n{3,}")


@dataclass(frozen=True)
class SourceDocument:
    source_path: str
    url: str
    title: str
    section: str
    content: str

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(f"{self.title}\n{self.content}".encode()).hexdigest()


def strip_html(text: str) -> str:
    text = HTML_COMMENT.sub("", text)
    text = LINE_BREAK.sub("\n", text)
    return HTML_TAG.sub("", text)


def strip_markup(text: str) -> str:
    return HEADING_ATTRIBUTES.sub(r"\1", strip_html(text))


def clean(text: str) -> str:
    parts = CODE.split(SHORTCODE.sub("", text))
    cleaned = [part if index % 2 else strip_markup(part) for index, part in enumerate(parts)]
    return BLANK_LINES.sub("\n\n", "".join(cleaned)).strip()


def page_url(source_path: Path) -> str:
    page = source_path.relative_to("content").with_suffix("")
    if page.name == "_index":
        page = page.parent
    return f"{SITE_URL}/{page.as_posix()}/"


def corpus_paths(corpus_root: Path) -> list[Path]:
    paths = sorted((corpus_root / "content").rglob("*.md"))
    return [path for path in paths if EXCLUDED_DIRECTORY not in path.parts]


def load_document(path: Path, corpus_root: Path) -> SourceDocument | None:
    post = frontmatter.load(path)
    content = clean(post.content)
    if len(content) < MIN_CONTENT_LENGTH:
        return None
    source_path = path.relative_to(corpus_root)
    return SourceDocument(
        source_path=source_path.as_posix(),
        url=page_url(source_path),
        title=post["title"],
        section=source_path.parts[2],
        content=content,
    )


def load_corpus(corpus_root: Path) -> list[SourceDocument]:
    documents = [load_document(path, corpus_root) for path in corpus_paths(corpus_root)]
    return [document for document in documents if document is not None]
