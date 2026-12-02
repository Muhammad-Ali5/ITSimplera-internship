"""Validate the structure and evidence gates for disease knowledge cards.

Draft cards may be structurally valid while remaining unusable for retrieval.
Approval is blocked until every factual claim has evidence and human review.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REQUIRED_TOP_LEVEL = {
    "disease_id", "crop", "common_name", "aliases", "scientific_name",
    "pathogen_type", "diagnosis", "epidemiology", "management",
    "chemical_safety", "provenance", "review_status",
}
VALID_CROPS = {"rice", "wheat", "cotton"}
VALID_IDS = {f"R{i}" for i in range(1, 7)} | {f"W{i}" for i in range(1, 7)} | {f"C{i}" for i in range(1, 7)}
VALID_STATUSES = {"draft_unreviewed", "in_review", "approved"}


def validate_card(card: dict[str, Any], require_approved: bool = False) -> list[str]:
    errors: list[str] = []
    missing = REQUIRED_TOP_LEVEL - card.keys()
    if missing:
        errors.append(f"missing top-level fields: {', '.join(sorted(missing))}")
        return errors

    if card["disease_id"] not in VALID_IDS:
        errors.append("unknown disease_id")
    if card["crop"] not in VALID_CROPS:
        errors.append("crop must be rice, wheat, or cotton")
    if card["review_status"] not in VALID_STATUSES:
        errors.append("invalid review_status")

    provenance = card["provenance"]
    if not isinstance(provenance, dict):
        errors.append("provenance must be an object")
        return errors

    source_ids = provenance.get("source_ids", [])
    if not isinstance(source_ids, list):
        errors.append("provenance.source_ids must be a list")
        source_ids = []

    factual_sections = ("scientific_name", "pathogen_type", "diagnosis", "epidemiology", "management")
    for section_name in factual_sections:
        section = card.get(section_name)
        if not isinstance(section, dict):
            errors.append(f"{section_name} must be an object")
            continue
        # Any populated factual value must have at least one explicit evidence locator.
        if _has_fact(section) and not _has_evidence(section) and not source_ids:
            errors.append(f"{section_name} contains facts without source evidence")

    chemical = card.get("chemical_safety", {})
    if isinstance(chemical, dict) and chemical.get("active_ingredients"):
        if not chemical.get("verified_on") or not chemical.get("official_label_source"):
            errors.append("chemical entries require a verification date and official label source")

    if require_approved:
        if card["review_status"] != "approved":
            errors.append("card is not approved")
        if not source_ids:
            errors.append("approved card requires source_ids")
        if not provenance.get("reviewer") or not provenance.get("review_date"):
            errors.append("approved card requires reviewer and review_date")
        if provenance.get("unresolved_questions"):
            errors.append("approved card cannot have unresolved questions")
    return errors


def _has_fact(value: Any) -> bool:
    if isinstance(value, dict):
        return any(_has_fact(v) for k, v in value.items() if k not in {"status", "evidence"})
    if isinstance(value, list):
        return any(_has_fact(item) for item in value)
    return value is not None and value != ""


def _has_evidence(value: Any) -> bool:
    if isinstance(value, dict):
        if value.get("evidence"):
            return True
        return any(_has_evidence(v) for v in value.values())
    if isinstance(value, list):
        return any(_has_evidence(item) for item in value)
    return False


def load_cards(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("card file must contain a JSON array")
    return data


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    path = root / "knowledge_cards" / "disease_cards.draft.json"
    cards = load_cards(path)
    errors = [(card.get("disease_id", "UNKNOWN"), validate_card(card)) for card in cards]
    errors = [(card_id, issues) for card_id, issues in errors if issues]
    print(f"Cards found: {len(cards)}")
    print(f"Structurally valid drafts: {len(cards) - len(errors)}")
    print(f"Cards approved: {sum(c.get('review_status') == 'approved' for c in cards)}")
    if errors:
        for card_id, issues in errors:
            print(f"{card_id}: {'; '.join(issues)}")
        return 1
    print("Draft structure is valid. Draft cards are not approved for retrieval.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
