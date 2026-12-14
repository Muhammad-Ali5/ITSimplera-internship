# Week 6: RAG + LangGraph

## Implemented
- Hybrid BM25 and optional Chroma retrieval.
- Metadata filters for crop/disease fields and reciprocal-rank fusion (RRF).
- Deterministic baseline reranker with stable tie-breaking.
- Evidence grading and citation provenance validation.
- Seven LangGraph nodes: retrieve, rerank, evidence grade, intent, chemical gate, answer, citation.
- Conditional safe outcomes: evidence-backed extractive response, no-answer, or chemical-blocked response.
- FastAPI endpoints: `/health`, `/chat`, `/diseases/{disease_id}`, `/sources/{source_id}`.
- Synthetic unit and API tests, including no-evidence and viral-disease chemical safety cases.

## Install and run
From the repository root:

```bash
python -m pip install -r week-5/requirements.txt
python -m pip install -r week-6/requirements.txt
PYTHONPATH=week-5/scripts:week-6/scripts uvicorn api:app --app-dir week-6/scripts --reload
```

The API returns `503` for retrieval endpoints when no approved BM25 index is configured. Configure `WEEK6_BM25_INDEX` to point to the approved Week 5 BM25 index. Do not create indexes from draft cards or unverified sources.

## Run tests
```bash
PYTHONPATH=week-5/scripts:week-6/scripts python -m pytest week-6/tests -q
```

The 20 parameterized query tests are synthetic software smoke tests. They do not count as the required 20 reviewed agricultural smoke questions.

## Important safety boundary
- Chemical/pesticide/dose questions are blocked until current official label and local registration evidence are integrated and verified.
- Virus disease IDs R6 and C1 trigger a block against chemical cure claims.
- The answer node is extractive. It does not generate disease diagnosis, treatment instructions or chemical recommendations.
- Provenance validation checks the presence of source ID, file and page fields. It does not establish scientific correctness or currency of a source.
- The reranker is a deterministic lexical baseline, not a trained cross-encoder.

## Acceptance status
**Implementation scaffold: present. Week 6: not yet accepted.**

Remaining acceptance evidence:
1. A real approved and verified source corpus, with persistent vector index built from it.
2. A reviewed set of 20 agricultural smoke questions, each with correct and valid citations.
3. Recall@10 check on seed questions and a reranker comparison.
4. End-to-end no-evidence and chemical-gate review against approved sources.
5. Full CI green. The current repository-wide lint workflow includes unresolved Week 5 lint findings; Week 6 CI will lint Week 6 code separately while continuing to run the Week 4/5 test suites.
