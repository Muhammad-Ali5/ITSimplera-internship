"""Extract chemical-like mentions and literal application units; never advise or calculate doses."""
from __future__ import annotations
import re
from typing import Any

CHEMICAL_TERMS = (
    "azoxystrobin", "propiconazole", "tebuconazole", "mancozeb",
    "carbendazim", "copper oxychloride", "imidacloprid", "thiamethoxam",
    "acetamiprid", "difenoconazole", "tricyclazole", "validamycin",
)
DOSE_PATTERN = re.compile(
    r"(?<!\\w)(\\d+(?:\\.\\d+)?\\s*(?:g|kg|mg|ml|l|litre|liter)"
    r"(?:\\s*(?:/|per)\\s*(?:l|litre|liter|acre|ha|hectare))?)(?!\\w)",
    re.IGNORECASE,
)
CONCENTRATION_PATTERN = re.compile(r"(?<!\\w)\\d+(?:\\.\\d+)?\\s*%(?!\\w)", re.I)

def extract_chemical_mentions(text: str, virus_disease_ids: set[str] | None = None,
                              disease_ids: set[str] | None = None) -> dict[str, Any]:
    """Return literal mentions and review flags. No dose conversion or treatment recommendation."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    lowered = text.casefold()
    chemicals = sorted({name for name in CHEMICAL_TERMS if re.search(
        r"(?<![a-z])" + re.escape(name) + r"(?![a-z])", lowered)})
    doses = sorted({m.group(1) for m in DOSE_PATTERN.finditer(text)})
    concentrations = sorted({m.group(0) for m in CONCENTRATION_PATTERN.finditer(text)})
    virus_ids = virus_disease_ids or set()
    ids = disease_ids or set()
    flags = []
    if chemicals and ids.intersection(virus_ids):
        flags.append("CHEMICAL_MENTION_ON_VIRAL_DISEASE_REQUIRES_REVIEW")
    if chemicals or doses or concentrations:
        flags.append("OFFICIAL_LABEL_AND_REGISTRATION_VERIFICATION_REQUIRED")
    return {"chemical_mentions": chemicals, "literal_dose_strings": doses,
            "literal_concentrations": concentrations, "flags": flags,
            "mode": "extract_only", "dose_inferred": False}
