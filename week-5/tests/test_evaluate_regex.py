from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from evaluate_regex import evaluate


def test_evaluation_uses_supplied_human_gold(tmp_path):
    rules = Path(__file__).resolve().parents[1] / "config" / "regex_rules.yaml"
    gold = tmp_path / "gold.jsonl"
    gold.write_text(
        json.dumps({"text": "wheat stripe rust", "expected_ids": ["wheat", "W2"]}) + "\n",
        encoding="utf-8",
    )
    result = evaluate(gold, rules)
    assert result["examples"] == 1
    assert result["true_positive"] == 2
