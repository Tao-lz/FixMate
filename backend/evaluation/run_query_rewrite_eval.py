from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any

from app.rag.query_rewriter import query_rewriter
from app.settings import settings
from app.rag.vector_store import vector_store_manager

from .retrieval_backend import BM25Retriever, DenseRetriever, RRFHybridRetriever
from .retrieval_utils import load_fixture_chunks
from .run_retrieval_eval import build_eval_store
from .run_retrieval_eval import reciprocal_rank


EVAL_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET = EVAL_DIR / "datasets" / "followup_eval_v1.jsonl"
DEFAULT_OUTPUT = EVAL_DIR / "results" / "query_rewrite_eval.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="对比原始追问与历史改写后问题的检索效果",
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_DATASET,
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
    )
    parser.add_argument("--top-k", type=int, default=5)
    return parser.parse_args()


def load_samples(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]


def unique_docs(hits) -> list[str]:
    docs: list[str] = []
    for hit in hits:
        if hit.doc_key not in docs:
            docs.append(hit.doc_key)
    return docs


def metrics(
    rows: list[dict[str, Any]],
    field: str,
) -> dict[str, float]:
    hit_at_1 = mean(
        row[field]["rr"] == 1.0
        for row in rows
    )
    mrr = mean(row[field]["rr"] for row in rows)
    recall_at_5 = mean(
        row[field]["recall_at_5"] for row in rows
    )
    return {
        "hit_at_1": round(hit_at_1, 4),
        "mrr_at_5": round(mrr, 4),
        "recall_at_5": round(recall_at_5, 4),
    }


def main() -> None:
    args = parse_args()
    settings.QUERY_REWRITE_ENABLED = True
    samples = load_samples(args.dataset)
    tokenizer = vector_store_manager.get_embedding_tokenizer()
    chunks = load_fixture_chunks(
        EVAL_DIR / "fixtures",
        tokenizer,
    )
    store = build_eval_store(
        chunks=chunks,
        rebuild=False,
    )
    hybrid = RRFHybridRetriever(
        dense=DenseRetriever(store),
        bm25=BM25Retriever(chunks),
        candidate_k=20,
        rrf_k=60,
    )

    rows: list[dict[str, Any]] = []

    for sample in samples:
        raw_hits = hybrid.search(
            sample["question"],
            top_k=args.top_k,
        )
        previous_user = next(
            (
                message["content"]
                for message in reversed(
                    sample["history"]
                )
                if message["role"] == "user"
            ),
            "",
        )
        recent_context = "\n".join(
            message["content"]
            for message in sample["history"][-4:]
        )
        user_augmented_query = (
            f"{previous_user} {sample['question']}"
        ).strip()
        context_augmented_query = (
            f"{recent_context}\n"
            f"当前问题：{sample['question']}"
        )
        user_augmented_hits = hybrid.search(
            user_augmented_query,
            top_k=args.top_k,
        )
        context_augmented_hits = hybrid.search(
            context_augmented_query,
            top_k=args.top_k,
        )
        rewritten_query = query_rewriter.rewrite(
            sample["question"],
            sample["history"],
        )
        rewritten_hits = hybrid.search(
            rewritten_query,
            top_k=args.top_k,
        )
        gold = set(sample["relevant_docs"])

        raw_docs = unique_docs(raw_hits)
        user_augmented_docs = unique_docs(
            user_augmented_hits
        )
        context_augmented_docs = unique_docs(
            context_augmented_hits
        )
        rewritten_docs = unique_docs(rewritten_hits)

        rows.append(
            {
                "id": sample["id"],
                "original_query": sample["question"],
                "expected_query": sample["expected_query"],
                "rewritten_query": rewritten_query,
                "user_augmented_query": user_augmented_query,
                "context_augmented_query": (
                    context_augmented_query
                ),
                "gold_docs": sample["relevant_docs"],
                "raw": {
                    "docs": raw_docs,
                    "rr": reciprocal_rank(raw_docs, gold),
                    "recall_at_5": (
                        len(set(raw_docs[:5]) & gold)
                        / len(gold)
                    ),
                },
                "user_augmented": {
                    "docs": user_augmented_docs,
                    "rr": reciprocal_rank(
                        user_augmented_docs,
                        gold,
                    ),
                    "recall_at_5": (
                        len(
                            set(user_augmented_docs[:5])
                            & gold
                        )
                        / len(gold)
                    ),
                },
                "context_augmented": {
                    "docs": context_augmented_docs,
                    "rr": reciprocal_rank(
                        context_augmented_docs,
                        gold,
                    ),
                    "recall_at_5": (
                        len(
                            set(context_augmented_docs[:5])
                            & gold
                        )
                        / len(gold)
                    ),
                },
                "rewritten": {
                    "docs": rewritten_docs,
                    "rr": reciprocal_rank(
                        rewritten_docs,
                        gold,
                    ),
                    "recall_at_5": (
                        len(set(rewritten_docs[:5]) & gold)
                        / len(gold)
                    ),
                },
            }
        )
        print(
            sample["id"],
            "->",
            rewritten_query,
            raw_docs[:3],
            rewritten_docs[:3],
        )

    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "samples": len(rows),
        "raw": metrics(rows, "raw"),
        "user_augmented": metrics(
            rows,
            "user_augmented",
        ),
        "context_augmented": metrics(
            rows,
            "context_augmented",
        ),
        "rewritten": metrics(rows, "rewritten"),
        "details": rows,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("\n原始追问:", result["raw"])
    print(
        "历史上一问拼接:",
        result["user_augmented"],
    )
    print(
        "历史上下文拼接:",
        result["context_augmented"],
    )
    print("改写后问题:", result["rewritten"])
    print("结果已写入:", args.output)


if __name__ == "__main__":
    main()
