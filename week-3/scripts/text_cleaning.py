"""Conservative text cleanup for extracted English and Urdu PDF text."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import ftfy


def clean_text(text: str) -> str:
    """Fix encoding, normalize Unicode, and join words split by line-end hyphens."""
    value = ftfy.fix_text(text or "")
    value = unicodedata.normalize("NFKC", value)
    value = value.replace("\u0643", "\u06a9").replace("\u064a", "\u06cc")
    value = value.replace("\u0649", "\u06cc")
    value = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", value)
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r" *\n *", "\n", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def remove_repeated_margins(records: list[dict], threshold: float = 0.6) -> list[dict]:
    """Remove repeated first/last non-empty lines when they occur on many pages."""
    if not records:
        return []
    candidates = []
    for record in records:
        lines = [
            line.strip()
            for line in record.get("extracted_text", "").splitlines()
            if line.strip()
        ]
        candidates.extend(lines[:1] + (lines[-1:] if len(lines) > 1 else []))
    counts = Counter(candidates)
    required = max(2, int(len(records) * threshold + 0.999))
    repeated = {line for line, count in counts.items() if count >= required}
    cleaned = []
    for record in records:
        updated = dict(record)
        lines = updated.get("extracted_text", "").splitlines()
        if lines and lines[0].strip() in repeated:
            lines = lines[1:]
        if lines and lines[-1].strip() in repeated:
            lines = lines[:-1]
        updated["extracted_text"] = clean_text("\n".join(lines))
        updated["cleaning_applied"] = True
        cleaned.append(updated)
    return cleaned


def clean_jsonl(input_path: Path, output_path: Path) -> int:
    lines = input_path.read_text(encoding="utf-8").splitlines()
    records = [json.loads(line) for line in lines if line.strip()]
    for record in records:
        record["extracted_text"] = clean_text(record.get("extracted_text", ""))
        record["cleaning_applied"] = True
    records = remove_repeated_margins(records)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    return len(records)


def main() -> int:
    parser = argparse.ArgumentParser(description="Clean extracted page text in JSONL format.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, default=Path("data/extracted/cleaned_pages.jsonl"))
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error(f"Input file not found: {args.input}")
    count = clean_jsonl(args.input, args.output)
    print(f"Pages cleaned: {count}")
    print(f"Output: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
