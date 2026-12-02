import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from chunker import chunk_record


def test_chunker_preserves_source_and_page():
    record = {
        "source_id": "SRC-1", "source_file": "guide.pdf", "page_number": 7,
        "extracted_text": "# Symptoms\n" + "leaf lesion " * 100,
    }
    chunks = chunk_record(record, target_tokens=20, overlap_tokens=5)
    assert chunks
    assert all(chunk["source_id"] == "SRC-1" for chunk in chunks)
    assert all(chunk["page_number"] == 7 for chunk in chunks)
    assert all(chunk["chunk_id"] for chunk in chunks)


def test_chunker_requires_provenance():
    with pytest.raises(ValueError, match="source_id"):
        chunk_record({"extracted_text": "some text"})


def test_chunker_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_record({"source_id": "x", "source_file": "a.pdf", "page_number": 1, "extracted_text": "abc"}, 10, 10)


def test_chunker_skips_empty_text():
    assert chunk_record({"source_id": "x", "source_file": "a.pdf", "page_number": 1, "extracted_text": ""}) == []
