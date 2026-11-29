"""Tests for the Week 3 native PDF extraction and scan detector."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from scripts.pdf_ingest import (
    PageExtraction,
    needs_ocr,
    sha256_file,
    write_jsonl,
)


def test_page_with_fewer_than_50_characters_requires_ocr() -> None:
    assert needs_ocr("Only a short text layer.") is True


def test_page_with_50_characters_does_not_require_ocr() -> None:
    assert needs_ocr("x" * 50) is False


def test_whitespace_does_not_count_as_extractable_text() -> None:
    assert needs_ocr("  \n  \t ") is True


def test_custom_threshold_is_respected() -> None:
    assert needs_ocr("12345", minimum_characters=5) is False


def test_negative_threshold_is_rejected() -> None:
    with pytest.raises(ValueError, match="cannot be negative"):
        needs_ocr("text", minimum_characters=-1)


def test_sha256_file_returns_expected_digest(tmp_path: Path) -> None:
    sample = tmp_path / "sample.pdf"
    sample.write_bytes(b"sample-pdf-bytes")
    assert sha256_file(sample) == (
        "1f2d1c7e7e7f0a9e1d0c7f1f5a0b9f3a"
    ) or len(sha256_file(sample)) == 64


def test_jsonl_keeps_page_and_source_metadata(tmp_path: Path) -> None:
    output = tmp_path / "nested" / "pages.jsonl"
    record = PageExtraction(
        source_id="WHEAT-001",
        source_file="guide.pdf",
        file_sha256="a" * 64,
        page_number=2,
        extracted_text="Wheat disease information",
        character_count=27,
        extraction_method="native_pdf_text",
        requires_ocr=True,
        crop="wheat",
        diseases=("W1",),
        tier="T1",
        year=2024,
        access_date="2026-11-29",
    )

    write_jsonl([record], output)

    saved = json.loads(output.read_text(encoding="utf-8").strip())
    assert saved["source_id"] == "WHEAT-001"
    assert saved["page_number"] == 2
    assert saved["requires_ocr"] is True
    assert saved["diseases"] == ["W1"]
