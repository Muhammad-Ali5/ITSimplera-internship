import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from validate_cards import load_cards, validate_card


def draft_card():
    return {
        "disease_id": "R1", "crop": "rice", "common_name": "Rice Blast",
        "aliases": {"english": [], "urdu": [], "roman_urdu": []},
        "scientific_name": {"value": None, "status": "unverified", "evidence": []},
        "pathogen_type": {"value": None, "status": "unverified", "evidence": []},
        "diagnosis": {"symptoms_by_plant_part": [], "growth_stages": [], "differentials": [], "distinguishing_signs": []},
        "epidemiology": {"infection_source": [], "spread_routes": [], "favourable_conditions": [], "regional_context": []},
        "management": {"cultural": [], "biological": [], "varietal": [], "chemical": [], "prevention": [], "sanitation": []},
        "chemical_safety": {"active_ingredients": [], "registration_status": "not_checked", "verified_on": None, "official_label_source": None},
        "provenance": {"source_ids": [], "field_evidence": [], "reviewer": None, "review_date": None, "unresolved_questions": []},
        "review_status": "draft_unreviewed",
    }


def test_empty_draft_is_structurally_valid_but_not_approved():
    card = draft_card()
    assert validate_card(card) == []
    assert "card is not approved" in validate_card(card, require_approved=True)


def test_factual_claim_without_evidence_is_rejected():
    card = draft_card()
    card["scientific_name"]["value"] = "Example pathogen"
    assert any("without source evidence" in error for error in validate_card(card))


def test_chemical_entry_requires_official_label_and_date():
    card = draft_card()
    card["management"]["chemical"] = ["Example active ingredient"]
    assert any("chemical entries require" in error for error in validate_card(card))


def test_invalid_crop_is_rejected():
    card = draft_card()
    card["crop"] = "maize"
    assert "crop must be rice, wheat, or cotton" in validate_card(card)


def test_approved_card_requires_reviewer_and_sources():
    card = draft_card()
    card["review_status"] = "approved"
    errors = validate_card(card, require_approved=True)
    assert any("source_ids" in error for error in errors)
    assert any("reviewer" in error for error in errors)


def test_all_18_draft_cards_are_present():
    path = Path(__file__).resolve().parents[1] / "knowledge_cards" / "disease_cards.draft.json"
    cards = load_cards(path)
    assert len(cards) == 18
    assert len({card["disease_id"] for card in cards}) == 18


def test_source_id_without_field_locator_does_not_approve_fact():
    card = draft_card()
    card["provenance"]["source_ids"] = ["SRC-001"]
    card["scientific_name"]["value"] = "Example pathogen"
    assert any("without source evidence" in error for error in validate_card(card))
