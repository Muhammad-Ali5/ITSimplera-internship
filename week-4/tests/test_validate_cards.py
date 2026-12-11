import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from validate_cards import load_cards, validate_card, validate_collection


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


def test_empty_draft_is_valid_but_not_approved():
    card = draft_card()
    assert validate_card(card) == []
    assert "card is not approved" in validate_card(card, require_approved=True)


def test_fact_without_source_locator_is_rejected():
    card = draft_card()
    card["scientific_name"]["value"] = "Unverified name"
    assert any("source_id and page/section locator" in error for error in validate_card(card))


def test_fact_with_source_id_and_page_locator_is_accepted():
    card = draft_card()
    card["scientific_name"]["value"] = "Example name"
    card["scientific_name"]["evidence"] = [{"source_id": "SRC-001", "page": 4}]
    assert not any("scientific_name contains facts" in error for error in validate_card(card))


def test_chemical_entry_requires_current_official_label_and_date():
    card = draft_card()
    card["chemical_safety"]["active_ingredients"] = ["Example ingredient"]
    errors = validate_card(card)
    assert "chemical entries require a verification date" in errors
    assert "chemical entries require an official label source" in errors
    assert "chemical entries require registration_status=verified_current" in errors


def test_management_chemical_text_alone_does_not_bypass_chemical_gate():
    card = draft_card()
    card["management"]["chemical"] = ["Example treatment"]
    errors = validate_card(card)
    assert any("management contains facts without" in error for error in errors)


def test_rice_tungro_and_cotton_leaf_curl_cannot_list_cure_ingredients():
    for disease_id, crop in (("R6", "rice"), ("C1", "cotton")):
        card = draft_card()
        card["disease_id"] = disease_id
        card["crop"] = crop
        card["chemical_safety"]["active_ingredients"] = ["Example ingredient"]
        errors = validate_card(card)
        assert f"{disease_id} must not list fungicides or bactericides as a cure" in errors


def test_invalid_crop_and_id_pair_is_rejected():
    card = draft_card()
    card["disease_id"] = "W1"
    assert "crop does not match disease_id prefix" in validate_card(card)


def test_approved_card_requires_review_evidence_and_no_open_questions():
    card = draft_card()
    card["review_status"] = "approved"
    errors = validate_card(card, require_approved=True)
    assert "approved card requires source_ids" in errors
    assert "approved card requires reviewer and review_date" in errors
    assert "approved card requires field_evidence" in errors


def test_all_18_expected_cards_are_present():
    path = Path(__file__).resolve().parents[1] / "knowledge_cards" / "disease_cards.draft.json"
    cards = load_cards(path)
    assert len(cards) == 18
    assert validate_collection(cards) == []


def test_duplicate_disease_ids_are_rejected():
    card = draft_card()
    errors = validate_collection([card, card.copy()])
    assert "expected exactly 18 disease cards; found 2" in errors
    assert "duplicate disease_id values found" in errors
