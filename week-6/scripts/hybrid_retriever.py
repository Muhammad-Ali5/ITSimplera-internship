"""Hybrid BM25/vector retrieval with metadata filters and reciprocal-rank fusion."""
from __future__ import annotations

from typing import Any

from bm25_index import BM25Index


def reciprocal_rank_fusion(
    ranked_lists: list[list[dict[str, Any]]], *, k: int = 60
) -> list[dict[str, Any]]:
    """Merge ranked lists by chunk ID using reciprocal-rank fusion."""
    if k < 1:
        raise ValueError("k must be positive")
    fused: dict[str, dict[str, Any]] = {}
    scores: dict[str, float] = {}
    for results in ranked_lists:
        seen: set[str] = set()
        for rank, item in enumerate(results, 1):
            chunk_id = item.get("chunk_id")
            if not chunk_id or chunk_id in seen:
                continue
            seen.add(chunk_id)
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
            fused.setdefault(chunk_id, item)
    return [
        {**fused[key], "rrf_score": score}
        for key, score in sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))
    ]


class HybridRetriever:
    """Combine BM25 and optional Chroma retrieval, then apply metadata filters."""

    def __init__(
        self,
        bm25: BM25Index,
        *,
        chroma_collection: Any | None = None,
        embedding_model: Any | None = None,
        rrf_k: int = 60,
    ) -> None:
        if (chroma_collection is None) != (embedding_model is None):
            raise ValueError("Chroma collection and embedding model must be supplied together")
        self.bm25 = bm25
        self.collection = chroma_collection
        self.embedding_model = embedding_model
        self.rrf_k = rrf_k

    @staticmethod
    def _matches_metadata(item: dict[str, Any], filters: dict[str, Any] | None) -> bool:
        if not filters:
            return True
        return all(item.get(key) == value for key, value in filters.items())

    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        filters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        if not query.strip():
            raise ValueError("query must not be empty")
        lexical = self.bm25.search(query, top_k=top_k * 4)
        ranked_lists = [lexical]
        if self.collection is not None and self.embedding_model is not None:
            vector = self.embedding_model.encode(
                ["query: " + query], normalize_embeddings=True
            )[0].tolist()
            response = self.collection.query(
                query_embeddings=[vector],
                n_results=top_k * 4,
                include=["documents", "metadatas", "distances"],
                where=filters or None,
            )
            vector_results = []
            ids = response.get("ids", [[]])[0]
            docs = response.get("documents", [[]])[0]
            metas = response.get("metadatas", [[]])[0]
            distances = response.get("distances", [[]])[0]
            for chunk_id, document, metadata, distance in zip(
                ids, docs, metas, distances, strict=False
            ):
                vector_results.append({
                    **(metadata or {}),
                    "chunk_id": chunk_id,
                    "text": document,
                    "vector_distance": distance,
                })
            ranked_lists.append(vector_results)
        fused = reciprocal_rank_fusion(ranked_lists, k=self.rrf_k)
        filtered = [
            item for item in fused if self._matches_metadata(item, filters)
        ]
        return filtered[:top_k]
