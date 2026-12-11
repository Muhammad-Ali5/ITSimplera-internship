"""LangGraph RAG flow with a strict evidence gate and extractive answer node."""
from __future__ import annotations

from typing import Any, TypedDict

from evidence_gate import grade_evidence
from hybrid_retriever import HybridRetriever


class RAGState(TypedDict, total=False):
    question: str
    retrieved: list[dict[str, Any]]
    evidence: dict[str, Any]
    answer: str
    citations: list[dict[str, Any]]
    status: str


NO_ANSWER = (
    "I cannot answer this safely because the available verified sources do not "
    "contain enough citable evidence. Please consult a qualified agricultural "
    "expert or provide an approved source document."
)


def build_graph(retriever: HybridRetriever):
    """Build and compile the Week 6 graph. Requires LangGraph at runtime."""

    def retrieve_node(state: RAGState) -> RAGState:
        return {"retrieved": retriever.search(state["question"], top_k=8)}

    def evidence_node(state: RAGState) -> RAGState:
        return {"evidence": grade_evidence(state.get("retrieved", []))}

    def answer_node(state: RAGState) -> RAGState:
        evidence = state["evidence"]
        if not evidence["sufficient"]:
            return {
                "answer": NO_ANSWER,
                "citations": [],
                "status": "no_answer",
            }
        # Extractive baseline: return source text only, not model-generated advice.
        selected = state["retrieved"][:3]
        excerpts = [item["text"].strip() for item in selected if item.get("text", "").strip()]
        if not excerpts:
            return {"answer": NO_ANSWER, "citations": [], "status": "no_answer"}
        return {
            "answer": "\n\n".join(excerpts),
            "citations": evidence["citations"],
            "status": "grounded_extractive",
        }

    try:
        from langgraph.graph import END, START, StateGraph
    except ImportError as exc:
        raise RuntimeError(
            "LangGraph is required. Install week-6/requirements.txt."
        ) from exc

    graph = StateGraph(RAGState)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("evidence_gate", evidence_node)
    graph.add_node("answer", answer_node)
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "evidence_gate")
    graph.add_edge("evidence_gate", "answer")
    graph.add_edge("answer", END)
    return graph.compile()
