# Week 6 evidence corpus and evaluation

## Evidence files
- `data/source_register.jsonl`: institutional source details and audit status.
- `data/evidence_chunks.jsonl`: concise paraphrased source statements, with source ID and page/section locator.
- `evaluation/smoke_questions.jsonl`: 20 draft retrieval questions and expected evidence chunk IDs.
- `scripts/evaluate_smoke.py`: Recall@K and citation-coverage evaluator.

## Sources checked 14 December 2026
1. NIAB, *Important Rice Diseases and Their Management*, pages 1–2. The PDF text for those pages was directly available and checked.
2. Central Cotton Research Institute, Plant Pathology Section. The page content was opened and checked.
3. Agriculture Department, Government of Sindh, *Diseases of Wheat and their Control*. The page content was opened and checked; rust descriptions and causal-organism names are transcribed as source-specific claims.

The source register records publisher, URL, access date and locator. Source terminology and spelling are retained where practical. Scientific names may reflect the original publication and have not been taxonomically reconciled.

## Run retrieval evaluation
Build a Week 5 BM25 index from approved JSONL records first, then run:

```bash
PYTHONPATH=week-5/scripts:week-6/scripts python week-6/evaluation/scripts/evaluate_smoke.py --index week-5/indexes/bm25.json --top-k 10 --output week-6/evaluation/report.json
```

The evaluator checks whether the expected chunk is retrieved and whether retrieved records have source provenance. It does not grade generated-answer factuality.

## Review status and acceptance
The 20 questions are explicitly labelled `draft_for_domain_review`. They are a reproducible engineering smoke set, not a claim of expert approval. A plant pathologist/internship reviewer must approve or correct the question, expected answer and source locator before they count as the official 20 reviewed questions. The wheat HTML page has section locators rather than page numbers; the citation validator accepts either a page number or a section locator.

No pesticide or chemical recommendations are included in the smoke set. The chemical gate blocks pesticide/dose requests pending current label and registration verification.
