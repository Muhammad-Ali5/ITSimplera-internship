"""Parameterized regression tests for configured crop/disease aliases and patterns."""
from pathlib import Path
import sys

import pytest
import yaml

from regex_engine import RegexEngine

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "config" / "regex_rules.yaml"
ENGINE = RegexEngine(RULES)


def _alias_cases():
    config = yaml.safe_load(RULES.read_text(encoding="utf-8"))
    cases = []
    for crop_id, item in config["crops"].items():
        for alias in [item["canonical"], *item["aliases"]]:
            cases.extend((alias, f"Farmer reports {alias}.", f"({alias.upper()})"))
    for disease_id, item in config["diseases"].items():
        for alias in [item["canonical"], *item["aliases"]]:
            cases.extend((alias, f"Possible {alias} was reported.", f"({alias.upper()})"))
    return cases


@pytest.mark.parametrize("text", _alias_cases())
def test_configured_aliases_are_recognized(text):
    result = ENGINE.extract(text)
    assert result["entities"]


@pytest.mark.parametrize(
    ("text", "category", "expected"),
    [
        ("Yellowing leaves are visible.", "symptoms", "yellowing"),
        ("The stem has lesions.", "symptoms", "lesions"),
        ("The plant is wilting.", "symptoms", "wilting"),
        ("Water-soaked spots appeared.", "symptoms", "water-soaked"),
        ("Inspect the leaf and root.", "plant_parts", "leaf"),
        ("Disease reached the panicle.", "plant_parts", "panicle"),
        ("The crop is at tillering.", "growth_stages", "tillering"),
        ("Cotton is in boll formation.", "growth_stages", "boll formation"),
        ("Temperature reached 28 C.", "weather", "28 c"),
        ("Humidity is 85% RH.", "weather", "85% rh"),
    ],
)
def test_configured_text_patterns(text, category, expected):
    assert expected in ENGINE.extract(text)["matched_terms"][category]


def test_unknown_crop_is_not_assigned():
    result = ENGINE.extract("Tomato leaves show yellowing.")
    assert not [item for item in result["entities"] if item["entity_type"] == "crop"]


def test_unknown_disease_is_not_assigned():
    result = ENGINE.extract("An unknown disease is affecting the field.")
    assert not [item for item in result["entities"] if item["entity_type"] == "disease"]


def test_non_string_input_is_rejected():
    with pytest.raises(TypeError):
        ENGINE.extract(None)


def test_virus_safety_ids_are_loaded_from_configuration():
    assert ENGINE.rules["safety"]["virus_disease_ids"] == ["R6", "C1"]


def test_alias_matching_does_not_match_inside_a_larger_word():
    result = ENGINE.extract("thericeblastword")
    assert not [item for item in result["entities"] if item["entity_type"] == "disease"]


def _expanded_alias_cases():
    """Create repeatable casing/context variants for every configured alias."""
    config = yaml.safe_load(RULES.read_text(encoding="utf-8"))
    aliases = []
    for section in ("crops", "diseases"):
        for item in config[section].values():
            aliases.extend([item["canonical"], *item.get("aliases", [])])
    cases = []
    for alias in aliases:
        cases.extend([
            alias,
            alias.upper(),
            alias.title(),
            f"Farmer observed {alias} in the field.",
            f"Report: ({alias}) was mentioned.",
            f"Possible issue: {alias}; needs inspection.",
        ])
    return sorted(set(cases))


@pytest.mark.parametrize("text", _expanded_alias_cases())
def test_generated_alias_regression_cases(text):
    """Exercise every configured alias across case and sentence variations."""
    assert RegexEngine(RULES).extract(text)["entities"]
