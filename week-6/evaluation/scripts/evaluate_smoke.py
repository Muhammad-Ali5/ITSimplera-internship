"""Evaluate Week 6 retrieval against a labelled JSONL smoke set."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from evidence_gate import validate_citations


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_no}: each JSONL row must be an object")
            rows.append(value)
    return rows


def evaluate(retriever: Any, questions: list[dict[str, Any]], *, top_k: int = 10) -> dict[str, Any]:
    if not questions:
        raise ValueError("Question set is empty")
    hits = 0
    citation_valid = 0
    rows = []
    for item in questions:
        results = retriever.search(item["question"], top_k=top_k)
        expected = item["expected_chunk_id"]
        hit = any(result.get("chunk_id") == expected for result in results)
        valid, citations = validate_citations(results)
        hits += int(hit)
        citation_valid += int(valid)
        rows.append({
            "question_id": item["question_id"],
            "expected_chunk_id": expected,
            "retrieved_chunk_ids": [r.get("chunk_id") for r in results],
            "expected_chunk_retrieved": hit,
            "has_valid_citations": valid,
            "citation_count": len(citations),
            "review_status": item.get("status", "unspecified"),
        })
    count = len(questions)
    return {
        "question_count": count,
        "recall_at_k": hits / count,
        "questions_with_citations": citation_valid,
        "citation_coverage": citation_valid / count,
        "results": rows,
        "interpretation": (
            "Engineering smoke check only. Do not report as expert-reviewed "
            "acceptance evidence while questions remain draft_for_domain_review."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument(
        "--questions",
        type=Path,
        default=Path(__file__).resolve().parent / "smoke_questions.jsonl",
    )
    parser.add_argument("--top-k", type=int, default=10)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    import sys
    scripts = Path(__file__).resolve().parents[2] / "scripts"
    week5_scripts = Path(__file__).resolve().parents[3] / "week-5" / "scripts"
    sys.path[:0] = [str(scripts), str(week5_scripts)]
    from bm25_index import BM25Index
    from hybrid_retriever import HybridRetriever

    report = evaluate(HybridRetriever(BM25Index.load(args.index)), read_jsonl(args.questions), top_k=args.top_k)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
