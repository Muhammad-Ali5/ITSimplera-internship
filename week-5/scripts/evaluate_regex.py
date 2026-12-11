"""Evaluate Regex extraction against a manually labelled JSONL gold set."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from regex_engine import RegexEngine

def evaluate(gold_path: Path, rules_path: Path) -> dict:
    engine = RegexEngine(rules_path)
    tp = fp = fn = 0
    examples = 0
    for line_no, line in enumerate(gold_path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row.get("expected_ids"), list):
            raise ValueError(f"Line {line_no}: expected_ids must be a list")
        predicted = {e["id"] for e in engine.extract(row["text"])["entities"]}
        expected = set(row["expected_ids"])
        tp += len(predicted & expected); fp += len(predicted - expected); fn += len(expected - predicted)
        examples += 1
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {"examples": examples, "true_positive": tp, "false_positive": fp,
            "false_negative": fn, "precision": precision, "recall": recall,
            "meets_targets": examples > 0 and precision >= .95 and recall >= .90}

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--gold", type=Path, required=True)
    p.add_argument("--rules", type=Path, default=Path("week-5/config/regex_rules.yaml"))
    args = p.parse_args()
    if not args.gold.is_file():
        p.error("Gold file not found. Create a human-labelled evaluation set; do not use generated labels.")
    result = evaluate(args.gold, args.rules)
    print(json.dumps(result, indent=2))
    return 0 if result["examples"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
