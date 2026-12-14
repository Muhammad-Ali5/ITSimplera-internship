"""FastAPI endpoints for chat, disease lookup and source lookup."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from bm25_index import BM25Index
from fastapi import FastAPI, HTTPException
from hybrid_retriever import HybridRetriever
from pydantic import BaseModel, Field
from service import RAGService


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    crop: str | None = None
    disease_id: str | None = None


class ChatResponse(BaseModel):
    question: str
    answer: str
    status: str
    citations: list[dict[str, Any]]


def load_records(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        item = json.loads(line)
        if not isinstance(item, dict):
            raise TypeError(f"Index line {line_number} must be an object")
        records.append(item)
    return records


def create_app(service: RAGService | None = None) -> FastAPI:
    app = FastAPI(title="Crop Disease RAG API", version="0.2.0")
    if service is None:
        index_path = Path(os.getenv("WEEK6_BM25_INDEX", "week-5/indexes/bm25.json"))
        if index_path.exists():
            service = RAGService(HybridRetriever(BM25Index.load(index_path)))

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "ready" if service else "no_index"}

    @app.post("/chat", response_model=ChatResponse)
    def chat(request: ChatRequest):
        if service is None:
            raise HTTPException(status_code=503, detail="No approved retrieval index is configured")
        filters = {
            key: value
            for key, value in {"crop": request.crop, "disease_ids": request.disease_id}.items()
            if value is not None
        }
        try:
            return service.ask(request.question, filters=filters or None)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.get("/diseases/{disease_id}")
    def disease(disease_id: str):
        if service is None:
            raise HTTPException(status_code=503, detail="No approved retrieval index is configured")
        return service.disease(disease_id)

    @app.get("/sources/{source_id}")
    def source(source_id: str):
        if service is None:
            raise HTTPException(status_code=503, detail="No approved retrieval index is configured")
        return service.source(source_id)

    return app


app = create_app()
