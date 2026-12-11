from pathlib import Path
import sys
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from chemical_parser import extract_chemical_mentions

def test_extracts_chemical_and_literal_dose_without_calculation():
    result = extract_chemical_mentions("Mancozeb 2 g/L was mentioned.")
    assert result["chemical_mentions"] == ["mancozeb"]
    assert result["literal_dose_strings"] == ["2 g/L"]
    assert result["dose_inferred"] is False

def test_viral_disease_chemical_mention_is_flagged():
    result = extract_chemical_mentions("Imidacloprid mentioned.", {"C1"}, {"C1"})
    assert "CHEMICAL_MENTION_ON_VIRAL_DISEASE_REQUIRES_REVIEW" in result["flags"]

def test_non_string_is_rejected():
    with pytest.raises(TypeError):
        extract_chemical_mentions(None)
