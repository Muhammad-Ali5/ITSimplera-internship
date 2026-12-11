# Week 6: RAG + LangGraph

## Scope
Implements the Days 26–30 roadmap: hybrid retrieval, reciprocal-rank fusion (RRF), provenance-based evidence gating, a no-answer path, a LangGraph workflow, and FastAPI endpoints.

## Current design
1. BM25 lexical retrieval reuses the Week 5 index.
2. Optional Chroma retrieval can be attached to the hybrid retriever when an approved persistent vector index and embedding model are available.
3. RRF combines lexical and vector rankings using stable chunk IDs.
4. The evidence gate accepts only chunks carrying chunk ID, source ID, source file and page number.
5. The initial answer node is extractive. It returns retrieved source text and citations, not generated pesticide advice.
6. Insufficient evidence returns a fixed no-answer response.
7. FastAPI exposes `/health`, `/chat`, `/diseases/{disease_id}` and `/sources/{source_id}`.

## Setup
From the repository root:

```bash
python -m pip install -r week-5/requirements.txt
python -m pip install -r week-6/requirements.txt
PYTHONPATH=week-5/scripts:week-6/scripts uvicorn api:app --app-dir week-6/scripts --reload
```

The API reports `503` for retrieval endpoints when no BM25 index exists. Build an index only from approved, verified page records using the Week 5 build command. Do not create an index from draft knowledge cards.

## Tests
```bash
python -m pytest week-6/tests -q
```

The 20 parameterized smoke cases are synthetic plumbing checks. They are not the official 20 reviewed agricultural smoke questions required for acceptance.

## Safety and limitations
- Evidence gating checks provenance fields. It does not prove that source content is scientifically correct or current.
- This phase does not yet generate LLM answers, treatment recommendations, or pesticide doses.
- Chemical safety currently relies on not generating chemical advice in the extractive baseline. A full deterministic chemical-policy integration and adversarial validation remain release tasks.
- Vector retrieval is optional and requires a real approved Chroma collection plus matching embedding model.
- No official reviewed source corpus is currently available in the branch to demonstrate an end-to-end agricultural answer with verified facts.

## Acceptance status
Implementation scaffold and synthetic tests are present. Do not mark Week 6 accepted until a real approved index is built, 20 reviewed questions produce valid citations, no-evidence cases correctly abstain, and chemical-gate tests pass.
