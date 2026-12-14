"""Service facade for the FastAPI and LangGraph workflow."""
from __future__ import annotations

from typing import Any

from rag_graph import build_graph


class RAGService:
    def __init__(self, retriever: Any) -> None:
        self.retriever = retriever
        self.graph = build_graph(retriever)

    def ask(
        self, question: str, *, filters: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        if not question.strip():
            raise ValueError("question must not be empty")
        state = self.graph.invoke({"question": question.strip(), "filters": filters or {}})
        return {
            "question": question.strip(),
            "answer": state["answer"],
            "status": state["status"],
            "citations": state.get("citations", []),
        }

    def disease(self, disease_id: str) -> dict[str, Any]:
        results = self.retriever.search(disease_id, top_k=5)
        return {"disease_id": disease_id, "results": results}

    def source(self, source_id: str) -> dict[str, Any]:
        matches = [
            record for record in self.retriever.bm25.records
            if str(record.get("source_id", "")) == source_id
        ]
        return {"source_id": source_id, "records": matches}
