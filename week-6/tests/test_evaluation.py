from __future__ import annotations

from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
EVALUATION_SCRIPTS = Path(__file__).resolve().parents[1] / "evaluation" / "scripts"
WEEK5 = Path(__file__).resolve().parents[2] / "week-5" / "scripts"
sys.path[:0] = [str(SCRIPTS), str(EVALUATION_SCRIPTS), str(WEEK5)]

from bm25_index import BM25Index
from hybrid_retriever import HybridRetriever
from evidence_gate import validate_citations
from evaluate_smoke import evaluate


def fixture():
    return {
        "chunk_id": "gold-1",
        "text": "Yellow rust pustules are bright yellow and arranged in stripes.",
        "source_id": "SRC-WHEAT",
        "source_file": "wheat-guide.html",
        "page_number": None,
        "section": "Yellow or stripe rust of wheat",
        "crop": "wheat",
    }


def test_section_locator_is_valid_citation_without_page_number():
    valid, citations = validate_citations([fixture()])
    assert valid
    assert citations[0]["section"] == "Yellow or stripe rust of wheat"
    assert citations[0]["page_number"] is None


def test_evaluation_reports_recall_and_citation_coverage():
    record = fixture()
    questions = [{
        "question_id": "Q1",
        "question": "yellow rust pustules stripes",
        "expected_chunk_id": "gold-1",
        "status": "draft_for_domain_review",
    }]
    report = evaluate(HybridRetriever(BM25Index([record])), questions, top_k=3)
    assert report["recall_at_k"] == 1.0
    assert report["citation_coverage"] == 1.0
    assert report["question_count"] == 1
