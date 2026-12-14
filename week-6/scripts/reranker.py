"""Deterministic baseline reranker; can be replaced by a validated cross-encoder."""
from __future__ import annotations

import re
from typing import Any

WORD = re.compile(r"[\w]+", re.UNICODE)


def rerank(
    query: str, candidates: list[dict[str, Any]], *, top_k: int = 8
) -> list[dict[str, Any]]:
    """Order candidates by query-term coverage with stable original-rank tie breaks."""
    if top_k < 1:
        raise ValueError("top_k must be positive")
    terms = set(WORD.findall(query.casefold()))
    scored = []
    for original_rank, item in enumerate(candidates):
        content = " ".join(
            str(item.get(key, "")) for key in ("text", "heading", "crop", "disease_ids")
        ).casefold()
        content_terms = set(WORD.findall(content))
        coverage = len(terms & content_terms) / max(len(terms), 1)
        scored.append((coverage, original_rank, item))
    scored.sort(key=lambda row: (-row[0], row[1]))
    return [{**item, "rerank_score": score} for score, _, item in scored[:top_k]]
