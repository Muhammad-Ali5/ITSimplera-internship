# Week 5: Regex and Indexing

**Official phase:** Days 21–25

## Required work

1. YAML-based Regex rules for crop and disease aliases.
2. Symptom, plant-part, growth-stage and weather patterns.
3. Chemical text parsing, unit normalization and conflict flags. Parsing is not a treatment recommendation.
4. At least 300 automated Regex tests.
5. Heading-aware chunks targeting 300–600 tokens with about 15% overlap.
6. Multilingual embeddings and a persistent Chroma collection.
7. BM25 lexical index.
8. Reproducible index build commands with source ID and page metadata on every chunk.
9. Measured Regex precision ≥0.95 and recall ≥0.90.

## Safety and evidence gates

- Week 4 draft cards are not approved knowledge. Do not index them as factual content.
- Source-register associations do not prove that a source has been inspected or ingested.
- Do not create a fake gold evaluation set or claim metrics without manually labelled examples.
- Chemical parsing extracts text only. It must not infer doses or recommend products.
- Verify the current pesticide authority and official lists from dated primary government notices.
- Every chunk must retain source ID, source file, page, verified crop/disease metadata and a stable chunk ID.

## Status

This file records the acceptance requirements. Week 5 is not complete until the YAML engine, tests, chunker, embeddings, Chroma/BM25 indexes, rebuild test and measured evaluation are implemented and run.

## Planned commands

```powershell
python -m pytest week-5/tests -q
python -m ruff check week-5/scripts week-5/tests
python week-5/scripts/build_index.py --input <approved-cleaned-pages.jsonl> --output-dir week-5/indexes
python week-5/scripts/evaluate_regex.py --gold week-5/evaluation/regex_gold.jsonl
```

Replace the input placeholder with an approved, real document output. Do not index empty or unreviewed draft content.
