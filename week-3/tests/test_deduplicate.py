"""Tests for exact and near-duplicate detection."""

import pytest

from scripts.deduplicate import detect_duplicates, jaccard_similarity


def test_jaccard_similarity():
    assert jaccard_similarity("rice blast disease", "rice blast disease") == 1.0


def test_empty_text_similarity():
    assert jaccard_similarity("", "") == 1.0
    assert jaccard_similarity("", "rice") == 0.0


def test_near_duplicate_is_flagged_above_threshold():
    records = [
        {"source_file": "a.pdf", "file_sha256": "a", "page_number": 1,
         "extracted_text": "rice blast symptoms leaf lesions"},
        {"source_file": "b.pdf", "file_sha256": "b", "page_number": 1,
         "extracted_text": "rice blast symptoms leaf lesions and spores"},
    ]
    result = detect_duplicates(records, threshold=0.7)
    assert result[0]["near_duplicates"]
    assert result[0]["near_duplicates"][0]["source_file"] == "b.pdf"


def test_invalid_threshold_is_rejected():
    with pytest.raises(ValueError):
        detect_duplicates([], threshold=0)
