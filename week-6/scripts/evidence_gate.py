"""Evidence grading and citation validation using page or section locators."""
from __future__ import annotations

from typing import Any

REQUIRED_FIELDS = ("chunk_id", "source_id", "source_file")


def validate_citations(chunks: list[dict[str, Any]]) -> tuple[bool, list[dict[str, Any]]]:
    citations = []
    for chunk in chunks:
        has_locator = chunk.get("page_number") not in (None, "") or chunk.get("section") not in (None, "")
        if has_locator and all(chunk.get(field) not in (None, "") for field in REQUIRED_FIELDS):
            citations.append({
                "chunk_id": str(chunk["chunk_id"]),
                "source_id": str(chunk["source_id"]),
                "source_file": str(chunk["source_file"]),
                "page_number": chunk.get("page_number"),
                "section": chunk.get("section", ""),
                "heading": chunk.get("heading", ""),
                "source_url": chunk.get("source_url", ""),
                "evidence_status": chunk.get("evidence_status", ""),
            })
    return bool(citations), citations


def grade_evidence(chunks: list[dict[str, Any]], *, minimum_chunks: int = 1) -> dict[str, Any]:
    if minimum_chunks < 1:
        raise ValueError("minimum_chunks must be at least one")
    _, citations = validate_citations(chunks)
    sufficient = len(citations) >= minimum_chunks
    return {
        "sufficient": sufficient,
        "reason": "evidence_found" if sufficient else "no_verified_citable_evidence",
        "citations": citations if sufficient else [],
    }
