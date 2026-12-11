"""Validate Week 4 disease cards and their evidence/review gates."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REQUIRED_TOP_LEVEL = {
    "disease_id", "crop", "common_name", "aliases", "scientific_name",
    "pathogen_type", "diagnosis", "epidemiology", "management",
    "chemical_safety", "provenance", "review_status",
}
CROP_BY_PREFIX = {"R": "rice", "W": "wheat", "C": "cotton"}
VALID_IDS = {f"{prefix}{number}" for prefix in CROP_BY_PREFIX for number in range(1, 7)}
VALID_STATUSES = {"draft_unreviewed", "in_review", "approved"}
FACTUAL_SECTIONS = (
    "scientific_name", "pathogen_type", "diagnosis", "epidemiology", "management",
)


def _is_nonempty(value: Any) -> bool:
    if isinstance(value, dict):
        return any(_is_nonempty(v) for k, v in value.items() if k not in {"status", "evidence"})
    if isinstance(value, (list, tuple)):
        return any(_is_nonempty(item) for item in value)
    return value is not None and value != ""


def _evidence_records(value: Any) -> list[dict[str, Any]]:
    """Return evidence objects found within a factual section."""
    found: list[dict[str, Any]] = []
    if isinstance(value, dict):
        evidence = value.get("evidence")
        if isinstance(evidence, list):
            found.extend(item for item in evidence if isinstance(item, dict))
        for key, child in value.items():
            if key != "evidence":
                found.extend(_evidence_records(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(_evidence_records(child))
    return found


def _valid_evidence(records: list[dict[str, Any]]) -> bool:
    return any(
        isinstance(item.get("source_id"), str) and item["source_id"].strip()
        and (
            (isinstance(item.get("locator"), str) and item["locator"].strip())
            or (isinstance(item.get("page"), (str, int)) and str(item["page"]).strip())
            or (isinstance(item.get("section"), str) and item["section"].strip())
        )
        for item in records
    )


def validate_card(card: dict[str, Any], require_approved: bool = False) -> list[str]:
    errors: list[str] = []
    if not isinstance(card, dict):
        return ["card must be an object"]

    missing = REQUIRED_TOP_LEVEL - card.keys()
    if missing:
        return [f"missing top-level fields: {', '.join(sorted(missing))}"]

    disease_id = card.get("disease_id")
    if disease_id not in VALID_IDS:
        errors.append("unknown disease_id")
    elif card.get("crop") != CROP_BY_PREFIX[disease_id[0]]:
        errors.append("crop does not match disease_id prefix")

    if card.get("crop") not in set(CROP_BY_PREFIX.values()):
        errors.append("crop must be rice, wheat, or cotton")
    if not isinstance(card.get("common_name"), str) or not card["common_name"].strip():
        errors.append("common_name must be a non-empty string")
    if card.get("review_status") not in VALID_STATUSES:
        errors.append("invalid review_status")

    aliases = card.get("aliases")
    if not isinstance(aliases, dict):
        errors.append("aliases must be an object")
    else:
        for language in ("english", "urdu", "roman_urdu"):
            if not isinstance(aliases.get(language), list):
                errors.append(f"aliases.{language} must be a list")

    provenance = card.get("provenance")
    if not isinstance(provenance, dict):
        errors.append("provenance must be an object")
        provenance = {}
    source_ids = provenance.get("source_ids", [])
    if not isinstance(source_ids, list):
        errors.append("provenance.source_ids must be a list")
        source_ids = []

    for section_name in FACTUAL_SECTIONS:
        section = card.get(section_name)
        if not isinstance(section, dict):
            errors.append(f"{section_name} must be an object")
            continue
        if _is_nonempty(section):
            records = _evidence_records(section)
            if not _valid_evidence(records):
                errors.append(f"{section_name} contains facts without a source_id and page/section locator")

    chemical_safety = card.get("chemical_safety")
    if not isinstance(chemical_safety, dict):
        errors.append("chemical_safety must be an object")
        chemical_safety = {}
    ingredients = chemical_safety.get("active_ingredients", [])
    if not isinstance(ingredients, list):
        errors.append("chemical_safety.active_ingredients must be a list")
        ingredients = []
    if ingredients:
        if not chemical_safety.get("verified_on"):
            errors.append("chemical entries require a verification date")
        if not chemical_safety.get("official_label_source"):
            errors.append("chemical entries require an official label source")
        if chemical_safety.get("registration_status") != "verified_current":
            errors.append("chemical entries require registration_status=verified_current")

    # These viral diseases must not be represented as curable by fungicides
    # or bactericides. Keep the chemical treatment list empty until a reviewed,
    # evidence-backed non-curative management description is available.
    if disease_id in {"R6", "C1"} and ingredients:
        errors.append(f"{disease_id} must not list fungicides or bactericides as a cure")

    if require_approved or card.get("review_status") == "approved":
        if card.get("review_status") != "approved":
            errors.append("card is not approved")
        if not source_ids:
            errors.append("approved card requires source_ids")
        if not provenance.get("reviewer") or not provenance.get("review_date"):
            errors.append("approved card requires reviewer and review_date")
        if provenance.get("unresolved_questions"):
            errors.append("approved card cannot have unresolved questions")
        if not provenance.get("field_evidence"):
            errors.append("approved card requires field_evidence")
    return errors


def load_cards(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("card file must contain a JSON array")
    return data


def validate_collection(cards: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    ids = [card.get("disease_id") for card in cards if isinstance(card, dict)]
    if len(cards) != 18:
        errors.append(f"expected exactly 18 disease cards; found {len(cards)}")
    if len(ids) != len(set(ids)):
        errors.append("duplicate disease_id values found")
    missing = VALID_IDS - set(ids)
    extra = set(ids) - VALID_IDS
    if missing:
        errors.append(f"missing disease IDs: {', '.join(sorted(missing))}")
    if extra:
        errors.append(f"unexpected disease IDs: {', '.join(sorted(extra))}")
    for card in cards:
        card_id = card.get("disease_id", "UNKNOWN") if isinstance(card, dict) else "UNKNOWN"
        errors.extend(f"{card_id}: {message}" for message in validate_card(card))
    return errors


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    path = root / "knowledge_cards" / "disease_cards.draft.json"
    cards = load_cards(path)
    errors = validate_collection(cards)
    approved = sum(card.get("review_status") == "approved" for card in cards)
    print(f"Cards found: {len(cards)}")
    print(f"Cards passing draft validation: {len(cards) - len(errors)}")
    print(f"Cards approved: {approved}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Draft structure is valid. Draft cards are not approved for retrieval.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
