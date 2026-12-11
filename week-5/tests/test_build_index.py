from pathlib import Path
import json, sys
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_index import build

def test_build_rejects_unverified_page(tmp_path):
    source = tmp_path / "pages.jsonl"
    source.write_text(json.dumps({"source_id":"S1","source_file":"a.pdf","page_number":1,
        "extracted_text":"Some page text.","source_verified":False,"review_status":"approved"}) + "\n")
    with pytest.raises(ValueError, match="source_verified"):
        build(source, tmp_path / "out")

def test_builds_bm25_and_chunks_with_provenance(tmp_path):
    source = tmp_path / "pages.jsonl"
    source.write_text(json.dumps({"source_id":"S1","source_file":"a.pdf","page_number":1,
        "extracted_text":"# Symptoms\n" + "rice blast lesion " * 80,
        "source_verified":True,"review_status":"approved","crop":"rice","disease_ids":["R1"]}) + "\n")
    count = build(source, tmp_path / "out")
    assert count > 0
    chunks = [json.loads(line) for line in (tmp_path / "out" / "chunks.jsonl").read_text().splitlines()]
    assert all(c["source_id"] == "S1" and c["page_number"] == 1 for c in chunks)
    assert (tmp_path / "out" / "bm25.json").is_file()
