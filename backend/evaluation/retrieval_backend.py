from collections import defaultdict
from dataclasses import dataclass

from langchain_chroma import Chroma
from rank_bm25 import BM25Okapi

from .retrieval_utils import (
    ChunkRecord,
    tokenize_for_bm25,
)


@dataclass(frozen=True)
class SearchHit:
    chunk_id: str
    doc_key: str
    text: str
    source: str
    rank: int
    score: float
    dense_distance: float | None = None
    bm25_score: float | None = None
    reranker_score: float | None = None


class DenseRetriever:
    def __init__(self, store: Chroma):
        self.store = store

    def search(
        self,
        query: str,
        top_k: int = 20,
    ) -> list[SearchHit]:
        results = self.store.similarity_search_with_score(
            query=query,
            k=top_k,
        )

        hits: list[SearchHit] = []

        for rank, (document, distance) in enumerate(
            results,
            start=1,
        ):
            metadata = document.metadata
            doc_key = metadata.get("eval_doc", "")
            chunk_index = int(
                metadata.get("chunk_index", 0)
            )
            chunk_id = metadata.get(
                "chunk_id",
                f"eval-{doc_key}-chunk-{chunk_index}",
            )

            hits.append(
                SearchHit(
                    chunk_id=chunk_id,
                    doc_key=doc_key,
                    text=document.page_content,
                    source=metadata.get("source", ""),
                    rank=rank,
                    score=float(distance),
                    dense_distance=float(distance),
                )
            )

        return hits


class BM25Retriever:
    def __init__(self, chunks: list[ChunkRecord]):
        self.chunks = chunks
        self.tokenized_corpus = [
            tokenize_for_bm25(chunk.text)
            for chunk in chunks
        ]
        self.bm25 = BM25Okapi(
            self.tokenized_corpus,
            k1=1.5,
            b=0.75,
        )

    def search(
        self,
        query: str,
        top_k: int = 20,
    ) -> list[SearchHit]:
        query_tokens = tokenize_for_bm25(query)

        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)

        ranked = sorted(
            (
                (index, float(score))
                for index, score in enumerate(scores)
                if score > 0
            ),
            key=lambda item: (-item[1], item[0]),
        )[:top_k]

        hits: list[SearchHit] = []

        for rank, (index, score) in enumerate(
            ranked,
            start=1,
        ):
            chunk = self.chunks[index]
            hits.append(
                SearchHit(
                    chunk_id=chunk.chunk_id,
                    doc_key=chunk.doc_key,
                    text=chunk.text,
                    source=chunk.source,
                    rank=rank,
                    score=score,
                    bm25_score=score,
                )
            )

        return hits


class RRFHybridRetriever:
    def __init__(
        self,
        dense: DenseRetriever,
        bm25: BM25Retriever,
        candidate_k: int = 20,
        rrf_k: int = 60,
    ):
        self.dense = dense
        self.bm25 = bm25
        self.candidate_k = candidate_k
        self.rrf_k = rrf_k

    def search(
        self,
        query: str,
        top_k: int = 20,
    ) -> list[SearchHit]:
        dense_hits = self.dense.search(
            query,
            top_k=self.candidate_k,
        )
        bm25_hits = self.bm25.search(
            query,
            top_k=self.candidate_k,
        )

        scores: dict[str, float] = defaultdict(float)
        hit_map: dict[str, SearchHit] = {}
        dense_distances = {
            hit.chunk_id: hit.score
            for hit in dense_hits
        }
        bm25_scores = {
            hit.chunk_id: hit.score
            for hit in bm25_hits
        }

        for hit in dense_hits:
            scores[hit.chunk_id] += (
                1.0 / (self.rrf_k + hit.rank)
            )
            hit_map.setdefault(hit.chunk_id, hit)

        for hit in bm25_hits:
            scores[hit.chunk_id] += (
                1.0 / (self.rrf_k + hit.rank)
            )
            hit_map.setdefault(hit.chunk_id, hit)

        ranked_ids = sorted(
            scores,
            key=lambda chunk_id: (
                -scores[chunk_id],
                chunk_id,
            ),
        )[:top_k]

        return [
            SearchHit(
                chunk_id=chunk_id,
                doc_key=hit_map[chunk_id].doc_key,
                text=hit_map[chunk_id].text,
                source=hit_map[chunk_id].source,
                rank=rank,
                score=scores[chunk_id],
                dense_distance=dense_distances.get(
                    chunk_id
                ),
                bm25_score=bm25_scores.get(chunk_id),
            )
            for rank, chunk_id in enumerate(
                ranked_ids,
                start=1,
            )
        ]
