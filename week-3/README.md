# Week 3: Document Extraction and OCR

**Phase:** Days 11–15  
**Project:** IT Simplera Crop Disease Assistant  
**Scope:** Extract text and tables from approved agricultural PDFs for rice, wheat, and cotton, including scanned-page OCR.

## Scope boundary

This phase processes PDF source documents. It does not classify crop photographs, train image models, or diagnose diseases from images. OCR reads text from scanned document pages only.

## Requirements and setup

- Python 3.11
- Tesseract OCR 5
- Tesseract language data: `eng` and `urd`
- Install Tesseract separately on Windows and ensure its installation folder is on PATH.

From the repository root in PowerShell:

```powershell
python -m pip install -r week-3/requirements-dev.txt
$env:Path += ";C:\Program Files\Tesseract-OCR"
tesseract --version
tesseract --list-langs
```

The language list must include `eng` and `urd`. If Tesseract is not on PATH, pass `--tesseract-cmd "C:\Program Files\Tesseract-OCR\tesseract.exe"` to the OCR script.

## Day 11: Native PDF extraction

Extracts native text page by page with PyMuPDF, flags pages with fewer than 50 characters for OCR, and writes source/page provenance to JSONL.

```powershell
python week-3/scripts/pdf_ingest.py "path\to\source.pdf" --source-id "EXACT-SOURCE-ID" --output week-3/data/extracted/pages.jsonl
```

Use the exact source ID and metadata from the Week 2 source register. Do not invent IDs, crop labels, disease IDs, tiers, or dates. Optional flags: `--crop`, `--diseases`, `--tier`, `--year`, `--access-date`.

## Day 12: OCR and confidence review

The OCR script preserves native text on pages with sufficient text and OCRs pages flagged as scanned. It renders at 300 DPI by default, applies grayscale/denoising/adaptive threshold preprocessing, supports English and Urdu, and flags OCR confidence below 60 for manual review.

```powershell
python week-3/scripts/ocr_pipeline.py "path\to\source.pdf" --source-id "EXACT-SOURCE-ID" --language eng+urd --output week-3/data/extracted/ocr_pages.jsonl
```

Useful options: `--all-pages`, `--dpi 300`, `--minimum-confidence 60`, `--tesseract-cmd "C:\Program Files\Tesseract-OCR\tesseract.exe"`. Do not treat low-confidence text as verified.

## Day 13: Text cleanup

Applies ftfy encoding repair, Unicode NFKC normalization, conservative Urdu kaf/yeh normalization, hyphenated line-break joining, whitespace cleanup, and repeated first/last page-line removal.

```powershell
python week-3/scripts/text_cleaning.py week-3/data/extracted/ocr_pages.jsonl --output week-3/data/extracted/cleaned_pages.jsonl
```

Review cleaned output against the source PDF, especially Urdu text, chemical names, measurements, and disease names. Cleanup must not change technical meaning.

## Day 14: Table extraction and duplicate detection

Extract PDF tables with pdfplumber into JSONL and Markdown:

```powershell
python week-3/scripts/table_extract.py "path\to\source.pdf" --source-id "EXACT-SOURCE-ID" --output-dir week-3/data/extracted/tables
```

Detect exact file-hash duplicates and near-duplicate extracted pages using Jaccard similarity:

```powershell
python week-3/scripts/deduplicate.py week-3/data/extracted/cleaned_pages.jsonl --output week-3/data/reports/dedup_report.jsonl --threshold 0.90
```

Near-duplicate matches are review flags, not automatic deletion decisions. Exact duplicates are identified by matching SHA-256 hashes.

## Day 15: Character Error Rate (CER)

Create a UTF-8 reference text file by manually transcribing the corresponding PDF page. Compare it with the OCR text for that same page:

```powershell
python week-3/scripts/cer.py week-3/data/references/page-01.txt week-3/data/hypotheses/page-01.txt --output week-3/data/reports/cer_page-01.json
```

CER is Levenshtein edit errors divided by the number of reference characters. Targets from the phase brief:
- Native PDF text CER: at most 5%.
- OCR CER: at most 15%.

Report measured results only. Do not use generated sample text as accuracy evidence. Keep reference transcriptions and OCR hypotheses paired to the same page and language.

## Tests and lint

Run from the repository root:

```powershell
python -m pytest week-3/tests -q
python -m ruff check week-3/scripts week-3/tests
```

## Week 3 acceptance checklist

- [x] Day 11 native PDF extraction and scan detection implemented.
- [x] Day 12 OCR, English/Urdu language selection, preprocessing, confidence, and manual-review flag implemented.
- [x] Day 13 Unicode/text cleanup and repeated margin-line cleanup implemented.
- [x] Day 14 PDF table extraction, SHA-256 exact duplicate detection, and Jaccard near-duplicate review implemented.
- [x] Day 15 CER calculation and JSON report implemented.
- [ ] Run the complete pipeline on the approved real PDFs and inspect outputs.
- [ ] Run and record local test and lint results.
- [ ] Manually transcribe representative English and Urdu pages and record measured CER.
- [ ] Review low-confidence OCR pages and extracted tables against original PDFs.
- [ ] Complete phase review with actual evidence.

**Code implementation is not the same as phase validation. Week 3 is complete only when the remaining evidence and review items above are finished.**

## Validation evidence (1 December 2026)

A local validation run was completed using the 15-page *Agricultural-Pesticide-Ordinance-Act.pdf* sample. Its source-register entry is `GEN-006` in `week-2/source_register.csv`.

Recorded results from the local run:

- OCR pipeline processed 15 pages and wrote `data/extracted/ordinance.jsonl`.
- The 15 pages were extracted using the native PDF text layer; no pages were flagged for manual review.
- Text cleanup processed 15 pages and wrote `data/extracted/ordinance_cleaned.jsonl`.
- Deduplication checked 15 records; 0 exact duplicates and 0 near-duplicate records were reported.
- Automated tests: `python -m pytest week-3/tests -q` -> 24 passed.
- Lint: `python -m ruff check week-3/scripts week-3/tests` -> all checks passed.

### Validation limitations

This sample validates native-text extraction, cleanup, deduplication, tests, and lint. It does **not** demonstrate scanned-page OCR accuracy because all 15 pages used the native text layer. No manually transcribed reference was prepared, so CER is **not measured**. Table extraction has not yet been recorded as validated against this sample. Do not report OCR CER, native-text CER, or table accuracy as measured results until reference data and a reviewed table sample are available.

The code implementation and automated checks are complete. Week 3 has a successful 15-page sample run, with scanned-page OCR/CER and table-output review documented as limitations rather than claimed as completed evidence.
