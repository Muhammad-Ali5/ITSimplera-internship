"""Calculate Character Error Rate (CER) against a manual transcription."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def edit_distance(reference: str, hypothesis: str) -> int:
    """Levenshtein distance using O(len(hypothesis)) memory."""
    previous = list(range(len(hypothesis) + 1))
    for row_index, ref_char in enumerate(reference, start=1):
        current = [row_index]
        for column_index, hyp_char in enumerate(hypothesis, start=1):
            cost = 0 if ref_char == hyp_char else 1
            current.append(min(
                current[-1] + 1,
                previous[column_index] + 1,
                previous[column_index - 1] + cost,
            ))
        previous = current
    return previous[-1]


def calculate_cer(reference: str, hypothesis: str) -> dict:
    if not reference:
        raise ValueError("Reference transcription must not be empty")
    errors = edit_distance(reference, hypothesis)
    return {
        "reference_characters": len(reference),
        "hypothesis_characters": len(hypothesis),
        "edit_errors": errors,
        "cer": errors / len(reference),
        "cer_percent": round(errors / len(reference) * 100, 2),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Measure OCR character error rate.")
    parser.add_argument("reference", type=Path, help="Manually verified transcription file")
    parser.add_argument("hypothesis", type=Path, help="OCR output text file")
    parser.add_argument("--output", type=Path, default=Path("data/reports/cer_report.json"))
    args = parser.parse_args()
    for path in (args.reference, args.hypothesis):
        if not path.is_file():
            parser.error(f"File not found: {path}")
    reference = args.reference.read_text(encoding="utf-8-sig")
    hypothesis = args.hypothesis.read_text(encoding="utf-8-sig")
    try:
        report = calculate_cer(reference, hypothesis)
    except ValueError as exc:
        parser.error(str(exc))
    report.update({
        "reference_file": str(args.reference),
        "hypothesis_file": str(args.hypothesis),
        "metric": "CER = Levenshtein edit errors / reference characters",
    })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"CER: {report['cer_percent']}%")
    print(f"Report: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
