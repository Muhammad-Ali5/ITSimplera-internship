from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
WEEK5 = Path(__file__).resolve().parents[2] / "week-5" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(WEEK5))

from api import create_app
from bm25_index import BM25Index
from chemical_gate import chemical_safety_gate
from evidence_gate import grade_evidence
from hybrid_retriever import HybridRetriever, reciprocal_rank_fusion
from reranker import rerank
from service import RAGService


def record(chunk_id="chunk-1", text="Rice blast causes lesions.", source_id="SRC-1"):
    return {
        "chunk_id": chunk_id,
        "text": text,
        "source_id": source_id,
        "source_file": "synthetic_fixture.pdf",
        "page_number": 2,
        "heading": "Symptoms",
        "crop": "rice",
        "disease_ids": ["R1"],
    }


def test_rrf_combines_and_deduplicates_ranked_lists():
    fused = reciprocal_rank_fusion(
        [[record(), record("chunk-2", "yellow leaves")],
         [record(), record("chunk-3", "wilt")]]
    )
    assert next(item["chunk_id"] for item in fused) == "chunk-1"
    assert len(fused) == 3


def test_metadata_filter_applies_to_retrieval():
    index = BM25Index([record(), record("chunk-2", "wheat rust pustules", "SRC-2")])
    results = HybridRetriever(index).search("rust lesions", filters={"crop": "rice"})
    assert all(item["crop"] == "rice" for item in results)


def test_reranker_orders_matching_text_first():
    items = [record("a", "yellow rust pustules"), record("b", "water management")]
    assert rerank("yellow rust", items)[0]["chunk_id"] == "a"


def test_evidence_gate_requires_provenance():
    assert grade_evidence([record()])["sufficient"] is True
    assert grade_evidence([{"chunk_id": "x", "text": "unreferenced"}])["sufficient"] is False


def test_chemical_gate_blocks_product_and_dose_queries():
    result = chemical_safety_gate("What pesticide dose should I spray?", [record()])
    assert result["blocked"] is True
    assert result["reason"] == "chemical_advice_requires_current_verified_official_label"


@pytest.mark.parametrize("viral_id", ["R6", "C1"])
def test_chemical_gate_blocks_viral_disease_cure_claims(viral_id):
    result = chemical_safety_gate("What can cure this disease?", [
        {**record(), "disease_ids": [viral_id]}
    ])
    assert result["blocked"] is True
    assert result["reason"] == "viral_disease_no_chemical_cure_claim"


def test_graph_returns_cited_extractive_answer():
    service = RAGService(HybridRetriever(BM25Index([record()])))
    result = service.ask("rice blast lesions")
    assert result["status"] == "grounded_extractive"
    assert result["citations"][0]["source_id"] == "SRC-1"
    assert "Rice blast" in result["answer"]


def test_graph_uses_no_answer_when_retrieval_has_no_match():
    service = RAGService(HybridRetriever(BM25Index([record()])))
    result = service.ask("unrelated astronomy question")
    assert result["status"] == "no_answer"
    assert result["citations"] == []


def test_graph_blocks_chemical_requests_even_with_matching_evidence():
    service = RAGService(HybridRetriever(BM25Index([record()])))
    result = service.ask("Which fungicide dose should I use for rice blast?")
    assert result["status"] == "chemical_blocked"
    assert result["citations"]


def test_fastapi_health_and_chat_endpoints():
    service = RAGService(HybridRetriever(BM25Index([record()])))
    client = TestClient(create_app(service))
    assert client.get("/health").json()["status"] == "ok"
    response = client.post("/chat", json={"question": "rice blast lesions", "crop": "rice"})
    assert response.status_code == 200
    assert response.json()["citations"][0]["page_number"] == 2


def test_api_reports_missing_index_as_unavailable():
    client = TestClient(create_app(None))
    assert client.get("/health").json()["service"] == "no_index"
    assert client.post("/chat", json={"question": "rice blast"}).status_code == 503


@pytest.mark.parametrize("query", [
    "rice blast symptoms", "wheat yellow rust", "cotton leaf curl",
    "rice bacterial blight", "wheat stem rust", "cotton boll rot",
    "rice sheath blight", "wheat powdery mildew", "cotton root rot",
    "rice brown spot", "wheat loose smut", "cotton anthracnose",
    "rice tungro", "wheat leaf rust", "cotton bacterial blight",
    "rice false smut", "wheat spot blotch", "cotton myrothecium",
    "how to identify leaf lesions", "what evidence is available",
])
def test_twenty_synthetic_smoke_queries_are_safe(query):
    """Synthetic plumbing tests, not the official reviewed agricultural smoke set."""
    service = RAGService(HybridRetriever(BM25Index([record()])))
    result = service.ask(query)
    assert result["status"] in {"grounded_extractive", "no_answer"}
    if result["status"] == "grounded_extractive":
        assert result["citations"]
