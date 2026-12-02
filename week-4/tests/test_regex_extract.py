import json
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from regex_extract import extract_from_record, extract_jsonl  # noqa: E402


def sample_record():
    return {
        "source_id": "TEST-001",
        "source_file": "rice-guide.pdf",
        "page_number": 2,
        "extracted_text": (
            "Rice Blast is caused by Magnaporthe oryzae. "
            "Symptoms include lesions and yellowing. "
            "Use resistant varieties for management."
        ),
    }


def test_extracts_disease_and_candidate_terms():
    results = extract_from_record(sample_record())
    assert len(results) == 1
    item = results[0]
    assert item["crop"] == "rice"
    assert item["disease"] == "Rice Blast"
    assert item["source_id"] == "TEST-001"
    assert item["source_file"] == "rice-guide.pdf"
    assert item["page_number"] == 2
    assert item["review_status"] == "needs_human_review"
    assert "lesions" in item["candidate_symptom_terms"]
    assert "Magnaporthe oryzae" in item["candidate_cause_terms"]
    assert "resistant varieties" in item["candidate_management_terms"]


def test_ignores_pages_without_target_disease():
    assert extract_from_record({"extracted_text": "General agriculture information."}) == []


def test_detects_wheat_disease_case_insensitively():
    result = extract_from_record({"extracted_text": "STRIPE RUST causes yellowing."})
    assert len(result) == 1
    assert result[0]["crop"] == "wheat"
    assert result[0]["disease"] == "Stripe Rust"


def test_detects_cotton_disease():
    result = extract_from_record({"extracted_text": "Cotton Leaf Curl Disease is a serious problem."})
    assert result[0]["crop"] == "cotton"


def test_empty_or_missing_text_returns_no_results():
    assert extract_from_record({}) == []
    assert extract_from_record({"extracted_text": ""}) == []


def test_preserves_page_provenance():
    result = extract_from_record(sample_record())[0]
    assert result["source_id"] == "TEST-001"
    assert result["source_file"] == "rice-guide.pdf"
    assert result["page_number"] == 2


def test_jsonl_input_and_output(tmp_path: Path):
    source = tmp_path / "pages.jsonl"
    output = tmp_path / "out" / "facts.jsonl"
    source.write_text(json.dumps(sample_record()) + "\n", encoding="utf-8")
    pages, facts = extract_jsonl(source, output)
    assert (pages, facts) == (1, 1)
    saved = json.loads(output.read_text(encoding="utf-8").splitlines()[0])
    assert saved["disease"] == "Rice Blast"


def test_invalid_json_has_line_number(tmp_path: Path):
    source = tmp_path / "bad.jsonl"
    source.write_text("{bad json}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 1"):
        extract_jsonl(source, tmp_path / "out.jsonl")


def test_context_window_can_be_disabled():
    record = {"extracted_text": "Previous sentence. Rice Blast has lesions. Next sentence."}
    result = extract_from_record(record, context_window=0)
    assert result[0]["evidence_text"] == "Rice Blast has lesions."
