from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.rag.chunking import split_document_content
from app.rag.text_tokenizer import tokenize_for_bm25


FIXTURE_METADATA = {
    "safety_notice": ("safety_notice", "Rev.C"),
    "operation_manual": ("operation_manual", "Rev.C"),
    "fault_codes": ("fault_code", "Rev.C"),
    "troubleshooting_guide": ("troubleshooting", "Rev.C"),
    "maintenance_sop": ("maintenance_sop", "Rev.C"),
    "parts_catalog": ("parts_catalog", "Rev.C"),
    "service_bulletins": ("service_bulletin", "2026-03"),
    "warranty_policy": ("other", "2026-03"),
}

@dataclass(frozen=True)
class ChunkRecord:
    chunk_id: str
    text: str
    doc_key: str
    source: str
    document_title: str
    section_path: str
    doc_category: str
    version_label: str
    chunk_index: int

    @property
    def metadata(self) -> dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "source": self.source,
            "document_title": self.document_title,
            "section_path": self.section_path,
            "eval_doc": self.doc_key,
            "doc_category": self.doc_category,
            "version_label": self.version_label,
            "chunk_index": self.chunk_index,
        }


def load_fixture_chunks(
    fixtures_dir: Path,
    tokenizer,
) -> list[ChunkRecord]:
    chunks: list[ChunkRecord] = []

    for file_path in sorted(fixtures_dir.glob("*.md")):
        doc_key = file_path.stem

        if doc_key not in FIXTURE_METADATA:
            continue

        category, version = FIXTURE_METADATA[doc_key]
        content = file_path.read_text(encoding="utf-8")

        document_chunks = split_document_content(
            content=content,
            document_title=file_path.name,
            tokenizer=tokenizer,
        )

        for text_chunk in document_chunks:
            chunks.append(
                ChunkRecord(
                    chunk_id=(
                        f"eval-{doc_key}-chunk-"
                        f"{text_chunk.chunk_index}"
                    ),
                    text=text_chunk.text,
                    doc_key=doc_key,
                    source=file_path.name,
                    document_title=file_path.name,
                    section_path=text_chunk.section_path,
                    doc_category=category,
                    version_label=version,
                    chunk_index=text_chunk.chunk_index,
                )
            )

    return chunks
