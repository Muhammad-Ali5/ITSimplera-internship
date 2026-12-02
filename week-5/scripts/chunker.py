"""Create heading-aware text chunks while preserving source/page provenance."""
from __future__ import annotations

import hashlib
import re
from typing import Any

HEADING = re.compile(r"^\s{0,3}(?:#{1,6}\s+|[A-Z][A-Z0-9 ,:/()_-]{4,}:?\s*$)")


def split_sections(text: str) -> list[tuple[str, str]]:
    sections: list[tuple[str, str]] = []
    heading = "Document"
    body: list[str] = []
    for line in text.splitlines():
        if HEADING.match(line.strip()) and body:
            sections.append((heading, "\n".join(body).strip()))
            heading, body = line.strip().lstrip("#").strip(), []
        elif HEADING.match(line.strip()) and not body:
            heading = line.strip().lstrip("#").strip()
        else:
            body.append(line)
    if body:
        sections.append((heading, "\n".join(body).strip()))
    return [(title, content) for title, content in sections if content]


def chunk_record(
    record: dict[str, Any], target_tokens: int = 450, overlap_tokens: int = 68
) -> list[dict[str, Any]]:
    """Approximate tokens with whitespace words; replace with model tokenizer before release."""
    if target_tokens < 1 or overlap_tokens < 0 or overlap_tokens >= target_tokens:
        raise ValueError("Require target_tokens > overlap_tokens >= 0")
    text = record.get("extracted_text", "")
    if not isinstance(text, str) or not text.strip():
        return []
    source_id = record.get("source_id")
    source_file = record.get("source_file")
    page = record.get("page_number")
    if not source_id or not source_file or page is None:
        raise ValueError("Each input page must include source_id, source_file, and page_number")

    chunks = []
    step = target_tokens - overlap_tokens
    for heading, section in split_sections(text) or [("Document", text)]:
        words = section.split()
        for start in range(0, len(words), step):
            part = words[start : start + target_tokens]
            if not part:
                continue
            content = " ".join(part)
            identity = f"{source_id}|{source_file}|{page}|{heading}|{start}|{content}"
            chunk_id = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:20]
            chunks.append({
                "chunk_id": chunk_id,
                "source_id": source_id,
                "source_file": source_file,
                "page_number": page,
                "heading": heading,
                "text": content,
                "token_count_approx": len(part),
            })
            if start + target_tokens >= len(words):
                break
    return chunks
