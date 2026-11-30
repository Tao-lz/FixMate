from dataclasses import dataclass
import re

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)

from ..settings import settings


def count_tokens(tokenizer, text: str) -> int:
    encoded = tokenizer(
        text,
        add_special_tokens=True,
        truncation=False,
        verbose=False,
    )
    return len(encoded["input_ids"])


HEADING_PATTERN = re.compile(
    r"^(#{1,6})\s+(.+?)\s*$"
)


@dataclass(frozen=True)
class DocumentChunk:
    text: str
    section_path: str
    chunk_index: int


def create_token_aware_splitter(
    tokenizer,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
):
    return RecursiveCharacterTextSplitter(
        chunk_size=(
            chunk_size
            if chunk_size is not None
            else settings.CHUNK_SIZE_TOKENS
        ),
        chunk_overlap=(
            chunk_overlap
            if chunk_overlap is not None
            else settings.CHUNK_OVERLAP_TOKENS
        ),
        length_function=lambda text: count_tokens(
            tokenizer,
            text,
        ),
        separators=[
            "\n## ",
            "\n# ",
            "\n\n",
            "\n",
            "。",
            "；",
            "，",
            " ",
            "",
        ],
    )


def split_sections(content: str):
    sections: list[tuple[str, str]] = []
    heading_path: list[str] = []
    body_lines: list[str] = []

    def flush() -> None:
        body = "\n".join(body_lines).strip()
        if not body:
            return
        section = " > ".join(heading_path) or "文档说明"
        sections.append((section, body))

    for line in content.splitlines():
        match = HEADING_PATTERN.match(line)
        if not match:
            body_lines.append(line)
            continue

        flush()
        body_lines = []
        level = len(match.group(1))
        title = match.group(2).strip()
        heading_path = heading_path[: level - 1]
        heading_path.append(title)

    flush()
    return sections


def split_document_content(
    content: str,
    document_title: str,
    tokenizer,
) -> list[DocumentChunk]:
    sections = split_sections(content)
    chunks: list[DocumentChunk] = []
    chunk_size = settings.CHUNK_SIZE_TOKENS
    base_overlap = settings.CHUNK_OVERLAP_TOKENS

    for section_path, body in sections:
        prefix = (
            f"[文档：{document_title[:100]}]\n"
            f"[章节：{section_path[:200]}]\n\n"
        )
        prefix_tokens = count_tokens(tokenizer, prefix)
        body_budget = max(80, chunk_size - prefix_tokens)
        overlap = min(
            base_overlap,
            max(10, body_budget // 3),
        )
        splitter = create_token_aware_splitter(
            tokenizer,
            chunk_size=body_budget,
            chunk_overlap=overlap,
        )

        for body_chunk in splitter.split_text(body):
            text = prefix + body_chunk.strip()
            chunks.append(
                DocumentChunk(
                    text=text,
                    section_path=section_path,
                    chunk_index=len(chunks),
                )
            )

    return chunks
