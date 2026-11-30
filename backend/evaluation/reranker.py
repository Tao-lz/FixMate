from pathlib import Path

from huggingface_hub import snapshot_download
from sentence_transformers import CrossEncoder

from app.settings import settings

from .retrieval_backend import SearchHit


class BGEReranker:
    def __init__(
        self,
        model_name: str = "BAAI/bge-reranker-base",
    ):
        local_path = Path(model_name).expanduser()
        if local_path.is_dir():
            model_path = str(local_path)
        else:
            model_path = snapshot_download(
                repo_id=model_name,
                endpoint=settings.HF_ENDPOINT,
                etag_timeout=20,
                max_workers=4,
            )
        self.model = CrossEncoder(
            model_path,
            max_length=512,
            device="cpu",
            local_files_only=True,
        )

    def score(
        self,
        query: str,
        texts: list[str],
    ) -> list[float]:
        if not texts:
            return []

        scores = self.model.predict(
            [(query, text) for text in texts],
            batch_size=16,
            show_progress_bar=False,
            convert_to_numpy=True,
        )
        return [float(score) for score in scores]


class RerankRetriever:
    def __init__(
        self,
        base_retriever,
        reranker: BGEReranker,
        candidate_k: int = 20,
    ):
        self.base_retriever = base_retriever
        self.reranker = reranker
        self.candidate_k = candidate_k

    def search(
        self,
        query: str,
        top_k: int = 20,
    ) -> list[SearchHit]:
        candidates = self.base_retriever.search(
            query,
            top_k=self.candidate_k,
        )
        scores = self.reranker.score(
            query,
            [hit.text for hit in candidates],
        )

        reranked = sorted(
            zip(candidates, scores),
            key=lambda item: (
                -item[1],
                item[0].chunk_id,
            ),
        )[:top_k]

        return [
            SearchHit(
                chunk_id=hit.chunk_id,
                doc_key=hit.doc_key,
                text=hit.text,
                source=hit.source,
                rank=rank,
                score=score,
                dense_distance=hit.dense_distance,
                bm25_score=hit.bm25_score,
                reranker_score=score,
            )
            for rank, (hit, score) in enumerate(
                reranked,
                start=1,
            )
        ]
