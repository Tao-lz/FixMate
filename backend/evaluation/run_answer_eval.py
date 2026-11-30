from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import time
from typing import Any

from app.rag.chain import build_messages
from app.rag.llm_client import llm_client
from app.rag.vector_store import vector_store_manager

from .retrieval_backend import (
    BM25Retriever,
    DenseRetriever,
    RRFHybridRetriever,
)
from .retrieval_utils import load_fixture_chunks
from .run_retrieval_eval import (
    build_eval_store,
    load_dataset,
    split_for_id,
)


EVAL_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET = EVAL_DIR / "datasets" / "x200_eval_v1.jsonl"
DEFAULT_OUTPUT = EVAL_DIR / "results" / "answer_eval.json"
NO_ANSWER_PATTERNS = (
    "没有找到",
    "没有相关信息",
    "未找到",
    "无法回答",
    "资料中没有",
    "信息不足",
)
CITATION_PATTERN = re.compile(
    r"\[来源[:：]\s*([^\]]+)\]"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="运行 RAG 最终答案与引用评测",
    )
    parser.add_argument(
        "--split",
        choices=["all", "dev", "test"],
        default="all",
    )
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
    )
    return parser.parse_args()


def normalize(text: str) -> str:
    return re.sub(
        r"[\s，。；：、,.!?！？:（）()\-]",
        "",
        text.lower(),
    )


def contains_fact(answer: str, fact: str) -> bool:
    normalized_answer = normalize(answer)
    normalized_fact = normalize(fact)
    if normalized_fact in normalized_answer:
        return True

    fragments = [
        fragment
        for fragment in re.split(
            r"[、，,；;和及]",
            fact,
        )
        if len(normalize(fragment)) >= 3
    ]
    return bool(fragments) and all(
        normalize(fragment) in normalized_answer
        for fragment in fragments
    )


def is_refusal(answer: str) -> bool:
    opening = answer[:180]
    return any(
        pattern in opening
        for pattern in NO_ANSWER_PATTERNS
    )


def main() -> None:
    args = parse_args()
    samples = load_dataset(DEFAULT_DATASET)
    if args.split != "all":
        samples = [
            sample
            for sample in samples
            if split_for_id(sample["id"]) == args.split
        ]
    if args.limit > 0:
        samples = samples[: args.limit]

    tokenizer = vector_store_manager.get_embedding_tokenizer()
    chunks = load_fixture_chunks(
        EVAL_DIR / "fixtures",
        tokenizer,
    )
    store = build_eval_store(
        chunks=chunks,
        rebuild=True,
    )
    hybrid = RRFHybridRetriever(
        dense=DenseRetriever(store),
        bm25=BM25Retriever(chunks),
        candidate_k=20,
        rrf_k=60,
    )

    rows: list[dict[str, Any]] = []

    for index, sample in enumerate(samples, start=1):
        started_at = time.perf_counter()
        hits = hybrid.search(
            sample["question"],
            top_k=args.top_k,
        )
        context = [
            {
                "content": hit.text,
                "source": hit.source,
                "document_id": hit.doc_key,
            }
            for hit in hits
        ]
        messages = build_messages(
            query=sample["question"],
            context=context,
        )
        response = llm_client.invoke(messages)
        answer = (
            response.content
            if isinstance(response.content, str)
            else str(response.content)
        )
        latency_ms = (
            time.perf_counter() - started_at
        ) * 1000

        expected_sources = {
            f"{doc_key}.md"
            for doc_key in sample["relevant_docs"]
        }
        cited_sources = {
            citation.strip()
            for citation in CITATION_PATTERN.findall(answer)
        }
        fact_hits = [
            contains_fact(answer, fact)
            for fact in sample["gold_facts"]
        ]
        refused = is_refusal(answer)
        citation_hits = (
            len(cited_sources & expected_sources)
            if expected_sources
            else 0
        )

        row = {
            "id": sample["id"],
            "split": split_for_id(sample["id"]),
            "category": sample["category"],
            "question": sample["question"],
            "should_refuse": sample["should_refuse"],
            "answer": answer,
            "retrieved_sources": sorted(
                {hit.source for hit in hits}
            ),
            "expected_sources": sorted(expected_sources),
            "cited_sources": sorted(cited_sources),
            "fact_coverage": (
                sum(fact_hits) / len(fact_hits)
                if fact_hits
                else None
            ),
            "all_facts_present": (
                all(fact_hits)
                if fact_hits
                else None
            ),
            "citation_hit": (
                citation_hits > 0
                if expected_sources
                else None
            ),
            "citation_precision": (
                citation_hits / len(cited_sources)
                if cited_sources
                else 0.0
            ),
            "refused": refused,
            "latency_ms": round(latency_ms, 2),
        }
        rows.append(row)
        print(
            f"[{index}/{len(samples)}] {sample['id']} "
            f"facts={row['fact_coverage']} "
            f"cite={row['citation_hit']} "
            f"refused={refused}"
        )

    answerable = [
        row for row in rows if not row["should_refuse"]
    ]
    unanswerable = [
        row for row in rows if row["should_refuse"]
    ]

    def ratio(values: list[bool]) -> float:
        return (
            round(sum(values) / len(values), 4)
            if values
            else 0.0
        )

    overall = {
        "samples": len(rows),
        "answerable_questions": len(answerable),
        "unanswerable_questions": len(unanswerable),
        "mean_fact_coverage": round(
            sum(
                row["fact_coverage"] or 0.0
                for row in answerable
            )
            / max(1, len(answerable)),
            4,
        ),
        "all_facts_present_rate": ratio([
            bool(row["all_facts_present"])
            for row in answerable
        ]),
        "citation_hit_rate": ratio([
            bool(row["citation_hit"])
            for row in answerable
        ]),
        "mean_citation_precision": round(
            sum(
                row["citation_precision"]
                for row in answerable
            )
            / max(1, len(answerable)),
            4,
        ),
        "unanswerable_refusal_rate": ratio([
            bool(row["refused"])
            for row in unanswerable
        ]),
        "answerable_false_refusal_rate": ratio([
            bool(row["refused"])
            for row in answerable
        ]),
        "p95_latency_ms": round(
            sorted(row["latency_ms"] for row in rows)[
                max(0, int(len(rows) * 0.95) - 1)
            ],
            2,
        ),
    }

    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "split": args.split,
        "top_k": args.top_k,
        "overall": overall,
        "details": rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(overall, ensure_ascii=False, indent=2))
    print("结果已写入:", args.output)


if __name__ == "__main__":
    main()
