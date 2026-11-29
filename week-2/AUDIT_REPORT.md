# Week 2 Audit Report

**Audit date:** 2026-11-29  
**Scope:** Agricultural source collection, disease coverage, access/rights, official regulatory evidence and CI.  
**Explicit exclusion:** Machine-learning models, image classification, image datasets and image diagnosis.

## Findings

| Area | Finding | Status |
|---|---|---|
| Crop/disease scope | Rice, wheat and cotton; 18 disease IDs | Confirmed |
| Initial source register | 61 records before deep-audit additions | Confirmed in repository |
| Deep-audit additions | 12 W2V records appended | Present; still `in_review` |
| Staging reconciliation | All 23 W2S rows have explicit dispositions | Administrative task complete; candidates not all approved |
| Disease coverage | Existing report shows at least 3 metadata-associated records per disease | Structural check only; content-level validation remains |
| Pakistan evidence | Several Pakistan-specific papers/institutional sources identified | Individual disease relevance and source review remains |
| Source rights | Rights/access conditions vary by publisher and source | Partial; verify per record before ingestion |
| DPP registered list | Official landing page identified; actual linked spreadsheet not captured | Pending |
| DPP banned list | Official PDF URL identified; binary not archived | Pending |
| SHA-256 manifest | Header only; no actual snapshots hashed | Pending |
| CI | Earlier branch checks passed; latest deep-verification head not confirmed | Not verified |
| Image/ML work | Excluded under revised text-only scope | Closed as out of scope |

## Reconciliation clarification

The 23 staged records W2S-001 through W2S-023 are all assigned a disposition in `staging_reconciliation.csv`. This is administrative reconciliation, not blanket approval. The row-level decisions include merges, index-only references, discovery leads, comparative studies, historical leads and rejections from core disease coverage. Any retained candidate must pass bibliographic, scientific relevance and rights checks before it is counted or ingested.

## Evidence quality rules

1. Count a source for a disease only when its actual content supports that disease.
2. A homepage or index is a discovery lead, not disease-specific evidence.
3. A Pakistan affiliation alone does not establish Pakistan field evidence.
4. Foreign trials do not establish Pakistan pesticide recommendations.
5. Public access or free download does not automatically grant reuse rights.
6. Historical sources may support biology or identification, not current pesticide advice.
7. Chemical products and doses require current registration and the exact official label.
8. Missing authors, dates, pages, licences or other metadata must remain explicitly unresolved.

## Regulatory transition

The official Press Information Department reported on 13 November 2026 that a legal and administrative package concerning transfer of plant-protection functions to NAFSA had been approved for further proceedings. Subsequent news reporting states that S.R.O. 2281(I)/2026 sets 1 December 2026 as the transfer date. The legal instrument itself must be checked in the Gazette or official Ministry/NAFSA publication before treating the transition as legally verified. The DPP pages remain useful historical sources but must not be assumed to be the current register after the effective transfer date.

## Required closure work

- Content-level review of all disease-source mappings and all 12 W2V additions.
- Verify >=3 genuinely relevant sources per disease and >=1 Pakistan-specific source per crop.
- Complete per-source rights/access decisions.
- Obtain current Pakistan extension guidance for wheat loose smut and powdery mildew.
- Capture actual DPP registered/banned files or successor-authority equivalents, with metadata and hashes.
- Run coverage and Ruff on this branch and confirm GitHub Actions status for the latest head.

## Verdict

**Administrative reconciliation: complete. Research expansion: complete for this review. Evidence acceptance: partial.** The project must not be marked fully Week 2 complete until source quality, rights, regulatory snapshots and final CI are evidenced. Image/ML dataset inventory is excluded and is not a blocker.