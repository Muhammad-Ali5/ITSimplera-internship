# Week 5: Regex and Indexing

**Official phase:** Days 21–25

## Implemented in this branch
- YAML-driven crop and disease alias extraction.
- Symptom, plant-part, growth-stage and weather pattern matching.
- Chemical mention and literal unit extraction with safety flags only.
- Heading-aware page chunking with stable IDs and source/page provenance.
- BM25 lexical index with save/load support.
- Optional Chroma persistent vector collection using multilingual-e5-base.
- Evaluation command for a human-labelled JSONL gold set.
- Unit tests and GitHub Actions checks.

## Required commands

```powershell
python -m pip install -r week-5/requirements.txt
python -m pytest week-5/tests -q
python -m ruff check week-5/scripts week-5/tests

# Optional dense index dependencies
python -m pip install -r week-5/requirements-indexing.txt

# Build only from approved, source-verified Week 3 page JSONL
python week-5/scripts/build_index.py --input path/to/approved_pages.jsonl --output-dir week-5/indexes --chroma

# Evaluate against a manually labelled gold file
python week-5/scripts/evaluate_regex.py --gold week-5/evaluation/regex_gold.jsonl
```

## Data and evaluation gates
- Input pages must contain source_id, source_file, page_number, source_verified=true and review_status=approved or verified.
- Week 4 draft cards are not approved knowledge and must not be indexed as factual content.
- The evaluation directory contains a schema example only, not a scored gold dataset.
- Precision/recall targets cannot be claimed until a reviewer labels the required 200-sentence set.
- Chemical parsing is extraction-only. It does not calculate doses or recommend treatment.
- Chemical claims require a current official label and registration verification.
- Virus-related disease IDs R6 and C1 trigger a human-review flag when chemicals are mentioned.

## Honest status
The code path and automated tests can be completed without inventing agricultural facts. Full corpus indexing and target evaluation remain blocked until genuine pages are verified and manually labelled. Chroma model downloads also require internet access on the machine running the build.
