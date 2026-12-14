"""Seven-node LangGraph RAG workflow with abstention and chemical safety."""
from __future__ import annotations

from typing import Any, TypedDict

from chemical_gate import chemical_safety_gate
from evidence_gate import grade_evidence
from hybrid_retriever import HybridRetriever
from reranker import rerank


class RAGState(TypedDict, total=False):
    question: str
    filters: dict[str, Any]
    retrieved: list[dict[str, Any]]
    reranked: list[dict[str, Any]]
    evidence: dict[str, Any]
    intent: str
    chemical_gate: dict[str, Any]
    answer: str
    citations: list[dict[str, Any]]
    status: str


NO_ANSWER = (
    "I cannot answer this safely because the available verified sources do not "
    "contain enough citable evidence. Please consult a qualified agricultural "
    "expert or provide an approved source document."
)
CHEMICAL_BLOCK = (
    "I cannot recommend a pesticide, chemical, product, or dose. That requires "
    "a current verified official label and local registration evidence."
)


def build_graph(retriever: HybridRetriever):
    """Compile the Week 6 graph. Treatment and prevention content stays source-extractive."""

    def retrieve_node(state: RAGState) -> RAGState:
        return {
            "retrieved": retriever.search(
                state["question"], top_k=20, filters=state.get("filters")
            )
        }

    def rerank_node(state: RAGState) -> RAGState:
        return {"reranked": rerank(state["question"], state.get("retrieved", []), top_k=8)}

    def evidence_node(state: RAGState) -> RAGState:
        return {"evidence": grade_evidence(state.get("reranked", []))}

    def intent_node(state: RAGState) -> RAGState:
        question = state["question"].casefold()
        intent = "prevention" if any(word in question for word in ("prevent", "prevention")) else (
            "treatment" if any(word in question for word in ("treat", "treatment", "cure")) else "general"
        )
        return {"intent": intent}

    def chemical_node(state: RAGState) -> RAGState:
        return {
            "chemical_gate": chemical_safety_gate(
                state["question"], state.get("reranked", [])
            )
        }

    def answer_node(state: RAGState) -> RAGState:
        evidence = state["evidence"]
        gate = state["chemical_gate"]
        if not evidence["sufficient"]:
            return {"answer": NO_ANSWER, "citations": [], "status": "no_answer"}
        if gate["blocked"]:
            return {
                "answer": CHEMICAL_BLOCK,
                "citations": evidence["citations"],
                "status": "chemical_blocked",
            }
        excerpts = [
            item["text"].strip()
            for item in state["reranked"][:3]
            if item.get("text", "").strip()
        ]
        if not excerpts:
            return {"answer": NO_ANSWER, "citations": [], "status": "no_answer"}
        return {
            "answer": "\n\n".join(excerpts),
            "citations": evidence["citations"],
            "status": "grounded_extractive",
        }

    def citation_node(state: RAGState) -> RAGState:
        if state.get("status") in {"grounded_extractive", "chemical_blocked"}:
            return state
        return {"citations": []}

    try:
        from langgraph.graph import END, START, StateGraph
    except ImportError as exc:
        raise RuntimeError(
            "LangGraph is required. Install week-6/requirements.txt."
        ) from exc

    graph = StateGraph(RAGState)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("rerank", rerank_node)
    graph.add_node("evidence_grade", evidence_node)
    graph.add_node("intent", intent_node)
    graph.add_node("chemical_gate", chemical_node)
    graph.add_node("answer", answer_node)
    graph.add_node("citation", citation_node)
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "rerank")
    graph.add_edge("rerank", "evidence_grade")
    graph.add_edge("evidence_grade", "intent")
    graph.add_edge("intent", "chemical_gate")
    graph.add_edge("chemical_gate", "answer")
    graph.add_edge("answer", "citation")
    graph.add_edge("citation", END)
    return graph.compile()
