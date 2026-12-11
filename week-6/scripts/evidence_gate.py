"""Deterministic evidence sufficiency and citation validation."""
from __future__ import annotations

from typing import Any


REQUIRED_CITATION_FIELDS = ("chunk_id", "source_id", "source_file", "page_number")


def validate_citations(chunks: list[dict[str, Any]]) -> tuple[bool, list[dict[str, Any]]]:
    valid = []
    for chunk in chunks:
        if all(chunk.get(field) not in (None, "") for field in REQUIRED_CITATION_FIELDS):
            valid.append({
                "chunk_id": str(chunk["chunk_id"]),
                "source_id": str(chunk["source_id"]),
                "source_file": str(chunk["source_file"]),
                "page_number": chunk["page_number"],
                "heading": chunk.get("heading", ""),
            })
    return bool(valid), valid


def grade_evidence(
    chunks: list[dict[str, Any]], *, minimum_chunks: int = 1
) -> dict[str, Any]:
    if minimum_chunks < 1:
        raise ValueError("minimum_chunks must be at least one")
    grounded, citations = validate_citations(chunks)
    sufficient = grounded and len(citations) >= minimum_chunks
    return {
        "sufficient": sufficient,
        "reason": "evidence_found" if sufficient else "no_verified_citable_evidence",
        "citations": citations if sufficient else [],
    }
