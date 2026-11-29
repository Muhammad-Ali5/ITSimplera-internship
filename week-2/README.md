# Week 2 - Agricultural Source Collection and Verification

**Phase:** Days 6-10  
**Project:** IT Simplera Crop Disease Assistant  
**Scope:** Text-based agricultural knowledge for rice, wheat and cotton (18 diseases). Image classification, image datasets, ML training and image diagnosis are excluded by the revised project scope.

## Goal

Collect authoritative agricultural references, verify disease relevance and source rights, document Pakistan-specific evidence, and preserve official pesticide-regulatory references with provenance.

## Current status (2026-11-29)

**Week 2 is structurally prepared, but not fully evidence-accepted.** The CI validator's fixed 61-row expectation was incompatible with the expanded 74-row register; that validator has now been changed to accept a minimum of 60 rows. A fresh Actions run is required to confirm the correction.

### Completed in the repository

- 61 pre-audit canonical source records were present.
- 12 research additions were appended as W2V-001 through W2V-012 and remain `in_review`.
- All 23 staging rows W2S-001 through W2S-023 have explicit dispositions in `staging_reconciliation.csv`. This closes administrative reconciliation only; it does not approve all candidates.
- Coverage tooling and a disease-to-source report exist for the 18 disease IDs.
- DPP registered and banned list landing pages and the banned-list PDF URL have been identified.
- The text-only scope decision is documented. The original Day 9 image dataset task is excluded and is not a pending deliverable.

### Outstanding acceptance gates

1. Complete source-by-source bibliographic, scientific relevance and rights review; do not count discovery leads or general indexes as disease evidence.
2. Confirm at least three genuinely relevant sources for each disease and at least one Pakistan-specific source per crop through content-level review, not metadata tags alone.
3. Archive the actual official registered and banned pesticide list files with exact source URLs, capture dates, filenames, file sizes and SHA-256 hashes. The registered spreadsheet direct URL is not yet exposed; the banned PDF is identified but not archived.
4. Verify the announced DPP-to-NAFSA transition against the Gazette/Ministry instrument and identify the successor authority's current register before any pesticide status is used. The transition is reported for 2026-12-01; do not treat secondary reporting as the legal instrument.
5. Obtain current Pakistan extension evidence for wheat loose smut and powdery mildew management. Historical/foreign trials are not current Pakistan product advice.
6. Download only documents whose access and reuse conditions have been checked.
7. Obtain human review of taxonomy, disease mappings, bibliography, scientific claims and rights.
8. Re-run coverage and Ruff on this branch and confirm GitHub Actions is green after the validator correction.

## Safety boundary

No pesticide product or dose is approved by Week 2 research. Chemical advice requires current registration by the competent Pakistani authority and the exact current product label for the crop and target. Never infer or calculate a dose. Viral diseases must not be described as curable with fungicides or bactericides.

## Local validation

From the repository root:

```powershell
python week-2/scripts/check_coverage.py
python -m ruff check week-1 week-2
```

The coverage script checks metadata associations only. Its success is not scientific or rights verification.

## Acceptance decision

Administrative staging reconciliation: complete.  
Research expansion: complete for this review.  
Scientific source and rights acceptance: partial.  
Official pesticide binary snapshots and hashes: not captured.  
Final branch CI: pending a fresh run after the validator correction.

Week 2 remains **partially complete** until the acceptance gates above are evidenced.

## Final engineering correction (2026-11-29)

The cumulative source register contains 74 populated records. The Week 1 CI validator still required exactly 61 records, causing the Week 2 workflow to fail before the Week 2 coverage and Ruff steps could execute. The validator has been updated on this branch to require at least 60 records instead of exactly 61. This fixes the identified stale row-count gate; it does not establish scientific source validity. A new GitHub Actions run must confirm the fix.
