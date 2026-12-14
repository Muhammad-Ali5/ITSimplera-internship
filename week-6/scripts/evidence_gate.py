"""Evidence grading and citation validation."""
from __future__ import annotations

from typing import Any

REQUIRED_CITATION_FIELDS = ("chunk_id", "source_id", "source_file", "page_number")


def validate_citations(chunks: list[dict[str, Any]]) -> tuple[bool, list[dict[str, Any]]]:
    """Return only records with complete, usable source provenance."""
    citations = []
    for chunk in chunks:
        if all(chunk.get(field) not in (None, "") for field in REQUIRED_CITATION_FIELDS):
            citations.append({
                "chunk_id": str(chunk["chunk_id"]),
                "source_id": str(chunk["source_id"]),
                "source_file": str(chunk["source_file"]),
                "page_number": chunk["page_number"],
                "heading": chunk.get("heading", ""),
            })
    return bool(citations), citations


def grade_evidence(
    chunks: list[dict[str, Any]], *, minimum_chunks: int = 1
) -> dict[str, Any]:
    if minimum_chunks < 1:
        raise ValueError("minimum_chunks must be at least one")
    _, citations = validate_citations(chunks)
    sufficient = len(citations) >= minimum_chunks
    return {
        "sufficient": sufficient,
        "reason": "evidence_found" if sufficient else "no_verified_citable_evidence",
        "citations": citations if sufficient else [],
    }
