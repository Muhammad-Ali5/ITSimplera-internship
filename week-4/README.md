# Week 4: Knowledge Curation and Evidence Extraction

**Official phase:** Days 16–20  
**Branch:** `week-4/knowledge-curation-evidence`

Week 4 covers evidence-backed curation of 18 disease cards: six rice, six wheat and six cotton diseases.

## Files

- `knowledge_cards/disease_cards.draft.json`: 18 draft cards. Facts remain blank unless supported by inspected source material.
- `scripts/validate_cards.py`: collection, schema, evidence-locator, chemical-safety and review validation.
- `tests/test_validate_cards.py`: regression tests for the validation gates.
- `data/ingestion_manifest.csv`: document-level ingestion audit. A source is counted only after the actual document is obtained and processed.
- `data/evidence_index.jsonl`: one JSON object per extracted evidence item, including source ID and page/section locator.
- `scripts/regex_extract.py`: retained candidate-evidence extraction utility.

## Evidence rules

1. Every factual claim must carry a source ID and page or section locator.
2. Scientific names and synonyms require at least two checked sources before approval.
3. Chemical entries require a dated, current official registration/label source. A source-register URL or an undated landing page is not proof of current registration.
4. Rice Tungro (R6) and Cotton Leaf Curl Disease (C1) must not be described as curable by fungicides or bactericides.
5. Drafts remain unapproved until a human reviewer, review date, source IDs and field-level evidence are recorded and unresolved questions are closed.

## Ingestion status

The source registers in Week 2 contain candidate records, including records marked `pending` or `in_review`. Those statuses are not proof that the original documents were downloaded, inspected and ingested. The ingestion manifest therefore starts empty. Do not claim the 40-source threshold until 40 document records have verifiable hashes and extraction status.

No disease facts, page locators, reviewer identity or chemical registration details have been invented to fill the cards. Source inspection and human review remain required.

## Commands

```powershell
python week-4/scripts/validate_cards.py
python -m pytest week-4/tests -q
```

The validator checks draft readiness and evidence gates. A passing draft validation does not mean the card is approved for retrieval.

## Acceptance checklist

- [x] 18 disease-card draft shells present.
- [x] Evidence, chemical-safety and human-review gates enforced.
- [x] Document ingestion manifest and evidence index formats created.
- [ ] Inspect and ingest at least 40 genuine source documents.
- [ ] Populate facts only from inspected sources and record page/section locators.
- [ ] Verify scientific names and synonyms against at least two checked sources.
- [ ] Verify chemical details against dated current official registration/label evidence.
- [ ] Complete human review for all 18 cards.
- [ ] Project-lead approval.

**Week 4 is not complete until every outstanding acceptance item is evidenced.**
