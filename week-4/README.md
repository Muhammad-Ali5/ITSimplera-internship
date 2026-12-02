# Week 4: Regex-Based Information Extraction

**Project:** IT Simplera Crop Disease Assistant  
**Input:** Week 3 cleaned page JSONL  
**Output:** `week-4/data/extracted/disease_facts.jsonl`

## Objective

Extract candidate disease-related evidence from the 18 diseases already selected for this project: six rice, six wheat, and six cotton diseases. This stage uses transparent Python regular expressions. It does not use an LLM, train a model, diagnose a crop, or generate treatment advice.

## What the script does

1. Reads cleaned page records from Week 3 JSONL.
2. Searches only the fixed list of 18 project diseases.
3. Collects the matching sentence and one sentence before and after it.
4. Tags possible symptom, cause, and management terms using small regex lists.
5. Keeps source ID, source filename, and page number for traceability.
6. Marks every result as `needs_human_review`.

The extracted terms are candidates only. A human must compare the evidence with the original source before using it as factual guidance.

## Run from the repository root

Install the Week 4 development tools:

```powershell
python -m pip install -r week-4/requirements.txt
```

Run the extractor on the cleaned Week 3 file:

```powershell
python week-4/scripts/regex_extract.py week-3/data/extracted/ordinance_cleaned.jsonl --output week-4/data/extracted/disease_facts.jsonl
```

Use a disease-information PDF's cleaned JSONL output when available. The pesticide ordinance may correctly produce zero records because it may not mention any of the 18 target diseases.

## Tests and lint

Run tests from the repository root:

```powershell
python -m pytest week-4/tests -q
python -m ruff check week-4/scripts week-4/tests
```

## Output record fields

| Field | Meaning |
|---|---|
| source_id | Source register identifier |
| source_file | Original PDF filename |
| page_number | Original PDF page number |
| crop | rice, wheat, or cotton |
| disease | One of the 18 target diseases |
| evidence_text | Matching sentence with nearby context |
| candidate_symptom_terms | Possible symptom keywords |
| candidate_cause_terms | Possible cause/pathogen keywords |
| candidate_management_terms | Possible management keywords |
| review_status | Always needs_human_review |

## Scope and limitations

- Uses regex rules only. No AI/LLM, model training, database, or new document collection.
- It can miss wording that is not in its small keyword lists.
- A keyword match does not prove that a statement is scientifically correct.
- It does not extract or recommend pesticide doses or chemical treatments.
- Empty output is valid when the input pages contain none of the 18 target disease names.
- OCR errors and PDF layout can affect matching; review evidence against the original PDF.

## Completion checklist

- [x] Rule-based extraction implemented for the 18 project diseases.
- [x] Candidate symptom, cause, and management terms tagged.
- [x] Source and page provenance retained.
- [x] Human-review status included.
- [x] Unit tests cover extraction, no-match pages, provenance, JSONL I/O, and invalid JSON.
- [x] Run tests locally: 9 Week 4 tests passed; 33 combined Week 3 and Week 4 tests passed.
- [x] Run Ruff locally: all Week 4 script and test checks passed.
- [x] Run the extractor on the available cleaned ordinance JSONL: 15 pages checked, 0 candidate records (valid because this ordinance does not contain the target disease names).
- [ ] Run on cleaned rice, wheat, and cotton disease-information pages when those Week 3 outputs are available.
- [ ] Manually inspect disease evidence against the original source pages; this requires relevant disease-page outputs.
