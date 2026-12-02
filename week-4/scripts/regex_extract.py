"""Rule-based extraction of disease evidence from cleaned Week 3 page JSONL."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

DISEASES = {
    "rice": ["Rice Blast", "Bacterial Leaf Blight", "Sheath Blight", "Brown Spot", "False Smut", "Rice Tungro"],
    "wheat": ["Leaf Rust", "Stripe Rust", "Stem Rust", "Powdery Mildew", "Spot Blotch", "Loose Smut"],
    "cotton": ["Cotton Leaf Curl Disease", "Bacterial Blight", "Root Rot", "Boll Rot", "Anthracnose", "Myrothecium Leaf Spot"],
}

PATTERNS = {
    "symptoms": re.compile(
        r"\b(symptom\w*|lesion\w*|yellow\w*|wilting|wilt\w*|blight|"
        r"rust pustule\w*|spot\w*|rot\w*|smut|mosaic|curl\w*|necrosis|"
        r"streak\w*|water-soaked|chlorosis|dieback)\b", re.IGNORECASE
    ),
    "causes": re.compile(
        r"\b(caus\w* by|pathogen\w*|fung\w*|bacter\w*|virus\w*|viral|"
        r"vector\w*|Rhizoctonia solani|Magnaporthe oryzae|Pyricularia oryzae|"
        r"Xanthomonas\w*|Puccinia\w*|Bipolaris\w*|Fusarium\w*|"
        r"Colletotrichum\w*|begomovirus)\b", re.IGNORECASE
    ),
    "management": re.compile(
        r"\b(manag\w*|control\w*|prevent\w*|resistant variet\w*|"
        r"crop rotation|seed treatment|sanitation|remove infected|"
        r"field hygiene|integrated disease management|rogue\w*|"
        r"balanced fertil\w*|certified seed)\b", re.IGNORECASE
    ),
}
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")


def extract_from_record(record: dict[str, Any], context_window: int = 1) -> list[dict[str, Any]]:
    """Return disease evidence candidates while retaining source/page provenance."""
    text = record.get("extracted_text") or ""
    if not isinstance(text, str) or not text.strip():
        return []

    sentences = [part.strip() for part in SENTENCE_SPLIT.split(text) if part.strip()]
    results: list[dict[str, Any]] = []
    seen: set[tuple[str, int]] = set()

    for crop, diseases in DISEASES.items():
        for disease in diseases:
            disease_re = re.compile(r"(?<!\w)" + re.escape(disease) + r"(?!\w)", re.IGNORECASE)
            for index, sentence in enumerate(sentences):
                if not disease_re.search(sentence) or (disease, index) in seen:
                    continue
                seen.add((disease, index))
                start = max(0, index - context_window)
                end = min(len(sentences), index + context_window + 1)
                evidence = " ".join(sentences[start:end])
                matches = {
                    category: sorted({m.strip() for m in pattern.findall(evidence)}, key=str.casefold)
                    for category, pattern in PATTERNS.items()
                }
                results.append({
                    "source_id": record.get("source_id"),
                    "source_file": record.get("source_file"),
                    "page_number": record.get("page_number"),
                    "crop": crop,
                    "disease": disease,
                    "evidence_text": evidence,
                    "candidate_symptom_terms": matches["symptoms"],
                    "candidate_cause_terms": matches["causes"],
                    "candidate_management_terms": matches["management"],
                    "review_status": "needs_human_review",
                })
    return results


def extract_jsonl(input_path: Path, output_path: Path) -> tuple[int, int]:
    """Read cleaned page records and write extracted candidate records."""
    records: list[dict[str, Any]] = []
    with input_path.open("r", encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
            if not isinstance(item, dict):
                raise TypeError(f"Expected a JSON object on line {line_number}")
            records.append(item)

    extracted = [fact for record in records for fact in extract_from_record(record)]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as target:
        for fact in extracted:
            target.write(json.dumps(fact, ensure_ascii=False) + "\n")
    return len(records), len(extracted)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Extract candidate disease evidence from cleaned Week 3 JSONL pages."
    )
    parser.add_argument("input", type=Path, help="Cleaned Week 3 page JSONL file")
    parser.add_argument(
        "--output", type=Path,
        default=Path("week-4/data/extracted/disease_facts.jsonl"),
        help="Output JSONL path",
    )
    args = parser.parse_args(argv)
    if not args.input.is_file():
        parser.error(f"Input file not found: {args.input}")
    try:
        pages, facts = extract_jsonl(args.input, args.output)
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    print(f"Pages checked: {pages}")
    print(f"Candidate records extracted: {facts}")
    print(f"Output: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
