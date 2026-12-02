# Week 4: Knowledge Curation and Evidence Extraction

**Official phase:** Days 16–20

The original internship brief defines Week 4 as knowledge-card curation. The earlier Regex extractor is retained as a candidate-evidence extraction utility, but it does not replace reviewed disease cards.

## Current contents

- `knowledge_cards/disease_cards.draft.json`: 18 structured draft shells.
- `scripts/validate_cards.py`: checks card structure and evidence/review gates.
- `tests/test_validate_cards.py`: tests those gates.
- `scripts/regex_extract.py`: extracts candidate evidence from cleaned Week 3 page JSONL.
- `data/extracted/disease_facts.jsonl`: candidate output; zero records can be valid for an input with no target disease mentions.

## Evidence rules

Do not fill factual fields from memory, search snippets or unreviewed source-register notes. Every factual claim needs a source ID and page/section locator. Scientific names and synonyms need at least two checked sources. Chemical entries need a dated current official registration/label source. Rice Tungro (R6) and Cotton Leaf Curl Disease (C1) must never be described as curable by fungicides or bactericides.

## Commands

```powershell
python week-4/scripts/validate_cards.py
python -m pytest week-4/tests -q
```

The validator confirms draft structure only. It does not approve cards for retrieval.

## Acceptance

- [x] 18 disease-card draft shells created.
- [x] Required sections represented.
- [x] Evidence and chemical-safety approval gates added.
- [ ] Inspect source documents and record page/section locators.
- [ ] Populate facts only from inspected sources.
- [ ] Review all 18 cards and record reviewer/date.
- [ ] Confirm at least 40 sources actually ingested.
- [ ] Project-lead approval.

**Week 4 remains partially complete until the review and ingestion gates are evidenced.**
