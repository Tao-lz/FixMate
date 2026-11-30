from __future__ import annotations

import time
from math import ceil
import argparse
import hashlib
import json
import math
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from typing import Any
from .retrieval_backend import (
    BM25Retriever,
    DenseRetriever,
    RRFHybridRetriever,
)
from .retrieval_utils import load_fixture_chunks
from .reranker import BGEReranker, RerankRetriever

import chromadb
from langchain_chroma import Chroma


EVAL_DIR = Path(__file__).resolve().parent
BACKEND_DIR = EVAL_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.rag.vector_store import vector_store_manager  # noqa: E402
from app.settings import settings  # noqa: E402

DEFAULT_FIXTURES_DIR = EVAL_DIR / "fixtures"
DEFAULT_DATASET = EVAL_DIR / "datasets" / "x200_eval_v1.jsonl"
DEFAULT_INDEX_DIR = EVAL_DIR / ".cache" / "vector_store"
COLLECTION_NAME = "x200_eval_v1"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="构建隔离评测集并运行检索基线",
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_DATASET,
    )
    parser.add_argument(
        "--fixtures-dir",
        type=Path,
        default=DEFAULT_FIXTURES_DIR,
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=10,
    )
    parser.add_argument(
        "--keep-index",
        action="store_true",
        help="复用已有评测向量库，不重新构建",
    )
    parser.add_argument(
        "--backend",
        choices=[
            "dense",
            "bm25",
            "hybrid",
            "hybrid-rerank",
        ],
        default="dense",
    )
    parser.add_argument(
        "--split",
        choices=["all", "dev", "test"],
        default="all",
    )
    parser.add_argument(
        "--candidate-k",
        type=int,
        default=20,
    )
    parser.add_argument(
        "--rrf-k",
        type=int,
        default=60,
    )
    parser.add_argument(
        "--dense-threshold",
        type=float,
        default=None,
        help="Dense L2 距离大于该值时拒绝回答",
    )
    parser.add_argument(
        "--bm25-threshold",
        type=float,
        default=None,
        help="BM25 最高分低于该值时拒绝回答",
    )
    parser.add_argument(
        "--reranker-threshold",
        type=float,
        default=None,
        help="Reranker 最高分低于该值时拒绝回答",
    )
    parser.add_argument(
        "--reranker-model",
        default="BAAI/bge-reranker-base",
    )
    parser.add_argument(
        "--rerank-candidate-k",
        type=int,
        default=20,
    )
    return parser.parse_args()


def load_dataset(path: Path) -> list[dict[str, Any]]:
    samples = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()
            if not line:
                continue

            try:
                sample = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"{path}:{line_number} JSON 格式错误"
                ) from exc

            required = {
                "id",
                "category",
                "question",
                "relevant_docs",
                "gold_facts",
                "should_refuse",
            }
            missing = required - sample.keys()
            if missing:
                raise ValueError(
                    f"{path}:{line_number} 缺少字段 {sorted(missing)}"
                )

            samples.append(sample)

    return samples


def split_for_id(sample_id: str) -> str:
    digest = hashlib.sha256(
        sample_id.encode("utf-8")
    ).hexdigest()
    return (
        "dev"
        if int(digest[:8], 16) % 100 < 70
        else "test"
    )


def build_eval_store(
    chunks,
    rebuild: bool,
) -> Chroma:
    base_store = vector_store_manager.get_vector_store()
    embeddings = base_store._embedding_function

    DEFAULT_INDEX_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(
        path=str(DEFAULT_INDEX_DIR),
    )

    if rebuild:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
    )
    store = Chroma(
        client=client,
        collection_name=collection.name,
        embedding_function=embeddings,
    )

    if not rebuild and collection.count() > 0:
        return store

    if not chunks:
        raise RuntimeError("评测语料为空")

    store.add_texts(
        texts=[chunk.text for chunk in chunks],
        metadatas=[chunk.metadata for chunk in chunks],
        ids=[chunk.chunk_id for chunk in chunks],
    )

    print(f"评测向量库已构建: chunks={len(chunks)}")
    return store

def unique_doc_order(hits) -> list[str]:
    ordered: list[str] = []
    seen: set[str] = set()

    for hit in hits:
        if hit.doc_key and hit.doc_key not in seen:
            seen.add(hit.doc_key)
            ordered.append(hit.doc_key)

    return ordered


def recall_at(ranked: list[str], gold: set[str], k: int) -> float:
    if not gold:
        return 0.0
    return len(set(ranked[:k]) & gold) / len(gold)


def reciprocal_rank(ranked: list[str], gold: set[str]) -> float:
    for index, doc_key in enumerate(ranked, start=1):
        if doc_key in gold:
            return 1.0 / index
    return 0.0


def ndcg_at(
    ranked: list[str],
    gold: set[str],
    k: int,
) -> float:
    dcg = 0.0
    for index, doc_key in enumerate(ranked[:k], start=1):
        if doc_key in gold:
            dcg += 1.0 / math.log2(index + 1)

    ideal_hits = min(len(gold), k)
    idcg = sum(
        1.0 / math.log2(index + 1)
        for index in range(1, ideal_hits + 1)
    )

    return dcg / idcg if idcg else 0.0


def average(values: list[float]) -> float:
    return round(mean(values), 4) if values else 0.0

def percentile(
    values: list[float],
    ratio: float,
) -> float:
    if not values:
        return 0.0

    ordered = sorted(values)
    index = max(
        0,
        min(
            len(ordered) - 1,
            ceil(len(ordered) * ratio) - 1,
        ),
    )
    return round(ordered[index], 2)

def evaluate(
    retriever,
    samples: list[dict[str, Any]],
    top_k: int,
    dense_threshold: float | None = None,
    bm25_threshold: float | None = None,
    reranker_threshold: float | None = None,
) -> dict[str, Any]:
    answerable = [
        sample
        for sample in samples
        if not sample["should_refuse"]
    ]
    unanswerable = [
        sample
        for sample in samples
        if sample["should_refuse"]
    ]

    details: list[dict[str, Any]] = []
    category_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    answerable_top_scores: list[float] = []
    unanswerable_top_scores: list[float] = []

    for sample in samples:
        started_at = time.perf_counter()
        results = retriever.search(
            query=sample["question"],
            top_k=top_k,
        )
        latency_ms = (
            time.perf_counter() - started_at
        ) * 1000

        dense_evidence = min(
            (
                hit.dense_distance
                for hit in results
                if hit.dense_distance is not None
            ),
            default=None,
        )
        bm25_evidence = max(
            (
                hit.bm25_score
                for hit in results
                if hit.bm25_score is not None
            ),
            default=None,
        )
        reranker_evidence = (
            results[0].reranker_score
            if results
            and results[0].reranker_score is not None
            else None
        )

        accepted = True
        if (
            dense_threshold is not None
            and dense_evidence is not None
        ):
            accepted = accepted and (
                dense_evidence <= dense_threshold
            )
        if (
            bm25_threshold is not None
            and bm25_evidence is not None
        ):
            accepted = accepted and (
                bm25_evidence >= bm25_threshold
            )
        if (
            reranker_threshold is not None
            and reranker_evidence is not None
        ):
            accepted = accepted and (
                reranker_evidence >= reranker_threshold
            )

        if not accepted:
            results = []

        ranked_docs = unique_doc_order(results)
        scores = [hit.score for hit in results]
        top_score = scores[0] if scores else None
        gold = set(sample["relevant_docs"])

        row = {
            "id": sample["id"],
            "split": split_for_id(sample["id"]),
            "category": sample["category"],
            "question": sample["question"],
            "should_refuse": sample["should_refuse"],
            "gold_docs": sample["relevant_docs"],
            "retrieved_docs": ranked_docs,
            "top_score": (
                round(top_score, 6)
                if top_score is not None
                else None
            ),
            "dense_top_distance": (
                round(dense_evidence, 6)
                if dense_evidence is not None
                else None
            ),
            "bm25_top_score": (
                round(bm25_evidence, 6)
                if bm25_evidence is not None
                else None
            ),
            "reranker_top_score": (
                round(reranker_evidence, 6)
                if reranker_evidence is not None
                else None
            ),
            "gate_accepted": accepted,
            "latency_ms": round(latency_ms, 2),
            "returned_context": bool(results),
            "recall_at_3": (
                recall_at(ranked_docs, gold, 3)
                if gold
                else None
            ),
            "recall_at_5": (
                recall_at(ranked_docs, gold, 5)
                if gold
                else None
            ),
            "rr_at_10": (
                reciprocal_rank(ranked_docs, gold)
                if gold
                else None
            ),
            "ndcg_at_10": (
                ndcg_at(ranked_docs, gold, 10)
                if gold
                else None
            ),
        }
        details.append(row)

        if sample["should_refuse"]:
            if top_score is not None:
                unanswerable_top_scores.append(
                    top_score
                )
            continue

        category_rows[sample["category"]].append(row)
        if top_score is not None:
            answerable_top_scores.append(top_score)

    overall = {
        "answerable_questions": len(answerable),
        "unanswerable_questions": len(unanswerable),
        "hit_at_1": average([
            row["rr_at_10"] == 1.0
            for row in (
                item
                for item in details
                if not item["should_refuse"]
            )
        ]),
        "recall_at_3": average([
            row["recall_at_3"]
            for row in (
                item
                for item in details
                if not item["should_refuse"]
            )
        ]),
        "recall_at_5": average([
            row["recall_at_5"]
            for row in (
                item
                for item in details
                if not item["should_refuse"]
            )
        ]),
        "mrr_at_10": average([
            row["rr_at_10"]
            for row in (
                item
                for item in details
                if not item["should_refuse"]
            )
        ]),
        "ndcg_at_10": average([
            row["ndcg_at_10"]
            for row in (
                item
                for item in details
                if not item["should_refuse"]
            )
        ]),
        "unanswerable_returned_context_rate": average([
            float(row["returned_context"])
            for row in details
            if row["should_refuse"]
        ]),
        "answerable_median_top_score": (
            round(median(answerable_top_scores), 6)
            if answerable_top_scores
            else None
        ),
        "unanswerable_median_top_score": (
            round(median(unanswerable_top_scores), 6)
            if unanswerable_top_scores
            else None
        ),
        "latency_p50_ms": percentile(
            [row["latency_ms"] for row in details],
            0.50,
        ),
        "latency_p95_ms": percentile(
            [row["latency_ms"] for row in details],
            0.95,
        ),
        "answerable_context_retention": average([
            float(row["gate_accepted"])
            for row in details
            if not row["should_refuse"]
        ]),
        "unanswerable_rejection_rate": average([
            float(not row["gate_accepted"])
            for row in details
            if row["should_refuse"]
        ]),
    }

    by_category: dict[str, dict[str, Any]] = {}
    for category, rows in sorted(category_rows.items()):
        by_category[category] = {
            "questions": len(rows),
            "recall_at_3": average([
                row["recall_at_3"] for row in rows
            ]),
            "recall_at_5": average([
                row["recall_at_5"] for row in rows
            ]),
            "mrr_at_10": average([
                row["rr_at_10"] for row in rows
            ]),
        }

    split_summary: dict[str, dict[str, Any]] = {}
    for split in ("dev", "test"):
        split_rows = [
            row
            for row in details
            if row["split"] == split
        ]
        if not split_rows:
            continue

        split_answerable = [
            row
            for row in split_rows
            if not row["should_refuse"]
        ]
        split_unanswerable = [
            row
            for row in split_rows
            if row["should_refuse"]
        ]
        split_summary[split] = {
            "answerable_questions": len(split_answerable),
            "unanswerable_questions": len(split_unanswerable),
            "recall_at_3": average([
                row["recall_at_3"]
                for row in split_answerable
            ]),
            "recall_at_5": average([
                row["recall_at_5"]
                for row in split_answerable
            ]),
            "mrr_at_10": average([
                row["rr_at_10"]
                for row in split_answerable
            ]),
            "unanswerable_returned_context_rate": average([
                float(row["returned_context"])
                for row in split_unanswerable
            ]),
        }

    return {
        "overall": overall,
        "by_category": by_category,
        "split_summary": split_summary,
        "details": details,
    }


def main() -> None:
    args = parse_args()
    samples = load_dataset(args.dataset)

    if args.split != "all":
        samples = [
            sample
            for sample in samples
            if split_for_id(sample["id"]) == args.split
        ]

    tokenizer = vector_store_manager.get_embedding_tokenizer()
    chunks = load_fixture_chunks(
        args.fixtures_dir,
        tokenizer,
    )
    bm25 = BM25Retriever(chunks)

    if args.backend == "bm25":
        retriever = bm25
    else:
        store = build_eval_store(
            chunks=chunks,
            rebuild=not args.keep_index,
        )
        dense = DenseRetriever(store)

        if args.backend == "dense":
            retriever = dense
        elif args.backend == "hybrid":
            retriever = RRFHybridRetriever(
                dense=dense,
                bm25=bm25,
                candidate_k=args.candidate_k,
                rrf_k=args.rrf_k,
            )
        else:
            reranker = BGEReranker(
                model_name=args.reranker_model,
            )
            retriever = RerankRetriever(
                base_retriever=RRFHybridRetriever(
                    dense=dense,
                    bm25=bm25,
                    candidate_k=args.candidate_k,
                    rrf_k=args.rrf_k,
                ),
                reranker=reranker,
                candidate_k=args.rerank_candidate_k,
            )

    metrics = evaluate(
        retriever,
        samples,
        args.top_k,
        dense_threshold=args.dense_threshold,
        bm25_threshold=args.bm25_threshold,
        reranker_threshold=args.reranker_threshold,
    )

    output_paths = {
        "dense": "dense_baseline.json",
        "bm25": "bm25_baseline.json",
        "hybrid": "hybrid_rrf.json",
        "hybrid-rerank": "hybrid_rerank.json",
    }
    output_path = (
        args.output
        or EVAL_DIR / "results" / output_paths[args.backend]
    )

    dataset_bytes = args.dataset.read_bytes()
    try:
        dataset_path = str(
            args.dataset.relative_to(EVAL_DIR)
        )
    except ValueError:
        dataset_path = str(args.dataset)

    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "backend": args.backend,
        "split": args.split,
        "chunk_size_tokens": settings.CHUNK_SIZE_TOKENS,
        "chunk_overlap_tokens": (
            settings.CHUNK_OVERLAP_TOKENS
        ),
        "chunk_count": len(chunks),
        "embedding_model": "BAAI/bge-small-zh-v1.5",
        "dataset": dataset_path,
        "dataset_sha256": hashlib.sha256(
            dataset_bytes
        ).hexdigest(),
        "samples": len(samples),
        "top_k": args.top_k,
        "candidate_k": (
            args.candidate_k
            if args.backend == "hybrid"
            else None
        ),
        "rrf_k": (
            args.rrf_k
            if args.backend == "hybrid"
            else None
        ),
        "dense_threshold": args.dense_threshold,
        "bm25_threshold": args.bm25_threshold,
        "reranker_threshold": args.reranker_threshold,
        "reranker_model": (
            args.reranker_model
            if args.backend == "hybrid-rerank"
            else None
        ),
        "rerank_candidate_k": (
            args.rerank_candidate_k
            if args.backend == "hybrid-rerank"
            else None
        ),
        **metrics,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    overall = result["overall"]
    print(
        f"\n{args.backend.upper()} 评测"
        f" ({args.split})"
    )
    print(f"样本数: {result['samples']}")
    print(f"Hit@1: {overall['hit_at_1']:.4f}")
    print(f"Recall@3: {overall['recall_at_3']:.4f}")
    print(f"Recall@5: {overall['recall_at_5']:.4f}")
    print(f"MRR@10: {overall['mrr_at_10']:.4f}")
    print(f"nDCG@10: {overall['ndcg_at_10']:.4f}")
    for split, split_metrics in result[
        "split_summary"
    ].items():
        print(
            f"{split}: Recall@5={split_metrics['recall_at_5']:.4f}, "
            f"MRR@10={split_metrics['mrr_at_10']:.4f}"
        )
    print(f"P50: {overall['latency_p50_ms']:.2f} ms")
    print(f"P95: {overall['latency_p95_ms']:.2f} ms")
    print(
        "无答案问题仍返回上下文比例: "
        f"{overall['unanswerable_returned_context_rate']:.4f}"
    )
    print(
        "可回答问题证据保留率: "
        f"{overall['answerable_context_retention']:.4f}"
    )
    print(
        "无答案问题拒绝率: "
        f"{overall['unanswerable_rejection_rate']:.4f}"
    )
    score_label = (
        "距离"
        if args.backend == "dense"
        else "相关性分数"
    )
    print(
        f"可回答问题 Top-1 {score_label}中位数: "
        f"{overall['answerable_median_top_score']}"
    )
    print(
        f"无答案问题 Top-1 {score_label}中位数: "
        f"{overall['unanswerable_median_top_score']}"
    )
    print(f"结果已写入: {output_path}")


if __name__ == "__main__":
    main()
