"""Detect exact document duplicates and near-duplicate extracted pages."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from itertools import combinations
from pathlib import Path


def normalized_tokens(text: str) -> set[str]:
    return set(re.findall(r"\w+", (text or "").casefold()))


def jaccard_similarity(left: str, right: str) -> float:
    a, b = normalized_tokens(left), normalized_tokens(right)
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def detect_duplicates(records: list[dict], threshold: float = 0.90) -> list[dict]:
    if not 0 < threshold <= 1:
        raise ValueError("threshold must be greater than 0 and at most 1")
    output = []
    for record in records:
        item = dict(record)
        item["exact_duplicate_of"] = None
        item["near_duplicates"] = []
        output.append(item)

    # Exact duplicates are documents with identical hashes but different filenames.
    seen_hashes: dict[str, str] = {}
    for item in output:
        digest = item.get("file_sha256")
        filename = item.get("source_file")
        if not digest:
            continue
        if digest in seen_hashes and filename != seen_hashes[digest]:
            item["exact_duplicate_of"] = seen_hashes[digest]
        else:
            seen_hashes[digest] = filename or digest

    for left_index, right_index in combinations(range(len(output)), 2):
        left, right = output[left_index], output[right_index]
        if left.get("file_sha256") == right.get("file_sha256"):
            continue
        score = jaccard_similarity(
            left.get("extracted_text", ""), right.get("extracted_text", "")
        )
        if score > threshold:
            left["near_duplicates"].append({
                "source_file": right.get("source_file"),
                "page_number": right.get("page_number"),
                "jaccard_similarity": round(score, 4),
            })
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="Find exact and near-duplicate PDF content.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, default=Path("data/extracted/dedup_report.jsonl"))
    parser.add_argument("--threshold", type=float, default=0.90)
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error(f"Input file not found: {args.input}")
    records = [json.loads(line) for line in args.input.read_text(encoding="utf-8").splitlines() if line.strip()]
    try:
        results = detect_duplicates(records, args.threshold)
    except ValueError as exc:
        parser.error(str(exc))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as stream:
        for result in results:
            stream.write(json.dumps(result, ensure_ascii=False) + "\n")
    exact = sum(bool(item["exact_duplicate_of"]) for item in results)
    near = sum(bool(item["near_duplicates"]) for item in results)
    print(f"Records checked: {len(results)}")
    print(f"Exact duplicate records: {exact}")
    print(f"Records with near duplicates: {near}")
    print(f"Report: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
