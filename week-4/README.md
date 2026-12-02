# Week 4: Regex-Based Information Extraction

**Project:** IT Simplera Crop Disease Assistant  
**Time-box:** 60 minutes  
**Input:** Week 3 cleaned page JSONL  
**Output:** `data/extracted/disease_facts.jsonl`

## Goal

Use small, readable Python regex rules to find mentions of the project's 18 target diseases and collect nearby sentences as evidence candidates. The script tags possible symptom, cause, and management words. Every record keeps its source ID, filename, and page number.

This is a simple extraction aid, not an expert diagnosis system. It does not invent missing facts, confirm a disease, approve pesticide advice, or replace human review. A keyword match is only a candidate.

## Run it

From the repository root in PowerShell:

```powershell
python -m pip install -r week-4/requirements.txt
python week-4/scripts/regex_extract.py week-3/data/extracted/ordinance_cleaned.jsonl --output week-4/data/extracted/disease_facts.jsonl
```

If the cleaned file is stored elsewhere, replace only the input path with its actual location. Run against the cleaned JSONL produced in Week 3, not the raw PDF.

## Test and lint

```powershell
python -m pytest week-4/tests -q
python -m ruff check week-4/scripts week-4/tests
```

## What is extracted

- Crop and disease labels from the fixed project list: 6 rice, 6 wheat, and 6 cotton diseases.
- The matching disease sentence plus one sentence before and after it as evidence context.
- Candidate symptom, cause, and management terms from small transparent regex lists.
- Source ID, source filename, and page number for traceability.
- `needs_human_review` status on every extracted record.

## 60-minute work plan

| Time | Task |
|---|---|
| 0–10 min | Confirm cleaned Week 3 JSONL input exists |
| 10–25 min | Run extraction script |
| 25–40 min | Run tests and Ruff |
| 40–50 min | Open output and inspect a few records against the source PDF |
| 50–60 min | Record actual counts and commit the results |

## Acceptance checklist

- [x] Regex extraction script created for all 18 project diseases.
- [x] Source/page provenance retained.
- [x] Candidate symptom, cause, and management terms tagged.
- [x] Human-review flag included; no unverified treatment recommendations.
- [x] Basic unit tests created.
- [ ] Run on the local cleaned Week 3 JSONL file.
- [ ] Confirm tests and lint pass locally.
- [ ] Inspect output against source pages and record the actual extracted count.

**Important:** A page containing only the pesticide ordinance may produce zero disease records. That is a valid result. Use the already collected disease-information PDFs for rice, wheat, and cotton as input. Do not add a large new dataset just to make the count look bigger.
