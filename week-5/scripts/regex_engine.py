"""Load YAML rules and extract deterministic crop/disease text entities."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml


def normalize_text(text: str) -> str:
    """Normalize whitespace and case while preserving Urdu characters."""
    return " ".join(text.casefold().split())


class RegexEngine:
    def __init__(self, rules_path: Path):
        raw = yaml.safe_load(rules_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict) or raw.get("version") != 1:
            raise ValueError("Unsupported or missing Regex rules version")
        self.rules: dict[str, Any] = raw
        self.crop_patterns = self._compile_aliases(
            (key, item["canonical"], item.get("aliases", []))
            for key, item in raw.get("crops", {}).items()
        )
        self.disease_patterns = self._compile_aliases(
            (key, item["canonical"], item.get("aliases", []))
            for key, item in raw.get("diseases", {}).items()
        )
        self.text_patterns = {
            category: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
            for category, patterns in raw.get("patterns", {}).items()
        }

    @staticmethod
    def _compile_aliases(items):
        compiled = []
        for identifier, canonical, aliases in items:
            for alias in {canonical, *aliases}:
                escaped = re.escape(normalize_text(alias)).replace(r"\ ", r"\s+")
                compiled.append(
                    (identifier, canonical, re.compile(rf"(?<!\w){escaped}(?!\w)", re.IGNORECASE))
                )
        return sorted(compiled, key=lambda item: len(item[2].pattern), reverse=True)

    @staticmethod
    def _find_aliases(text: str, patterns, entity_type: str) -> list[dict[str, str]]:
        normalized = normalize_text(text)
        found = []
        seen = set()
        for identifier, canonical, pattern in patterns:
            match = pattern.search(normalized)
            key = (entity_type, identifier)
            if match and key not in seen:
                found.append({
                    "entity_type": entity_type,
                    "id": identifier,
                    "canonical": canonical,
                    "matched_text": match.group(0),
                })
                seen.add(key)
        return found

    def extract(self, text: str) -> dict[str, Any]:
        """Extract entities only. This function does not diagnose or recommend treatment."""
        if not isinstance(text, str):
            raise TypeError("text must be a string")
        entities = self._find_aliases(text, self.crop_patterns, "crop")
        entities.extend(self._find_aliases(text, self.disease_patterns, "disease"))
        normalized = normalize_text(text)
        matched = {
            category: sorted({
                match.group(0)
                for pattern in patterns
                for match in pattern.finditer(normalized)
            })
            for category, patterns in self.text_patterns.items()
        }
        return {"entities": entities, "matched_terms": matched}

