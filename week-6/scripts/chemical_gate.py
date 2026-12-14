"""Conservative chemical and pathogen safety gate for user questions."""
from __future__ import annotations

import re
from typing import Any

CHEMICAL_INTENT = re.compile(
    r"\b(chemical|pesticide|fungicide|bactericide|insecticide|dose|dosage|spray|"
    r"medicine|treatment|which product|how much|ml per|g per)\b",
    re.IGNORECASE,
)
VIRAL_IDS = {"R6", "C1"}


def chemical_safety_gate(
    question: str, retrieved: list[dict[str, Any]]
) -> dict[str, Any]:
    """Block chemical-treatment generation; never infer label or dose data."""
    asks_chemical = bool(CHEMICAL_INTENT.search(question))
    disease_ids = {
        str(disease_id)
        for item in retrieved
        for disease_id in (
            item.get("disease_ids", [])
            if isinstance(item.get("disease_ids", []), list)
            else [item.get("disease_ids")]
        )
        if disease_id
    }
    viral_context = bool(disease_ids & VIRAL_IDS)
    blocked = asks_chemical or viral_context
    if viral_context:
        reason = "viral_disease_no_chemical_cure_claim"
    elif asks_chemical:
        reason = "chemical_advice_requires_current_verified_official_label"
    else:
        reason = "no_chemical_recommendation_requested"
    return {
        "allowed": not blocked,
        "blocked": blocked,
        "reason": reason,
        "disease_ids": sorted(disease_ids),
    }
