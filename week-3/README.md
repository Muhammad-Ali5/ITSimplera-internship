# Week 3: Document Extraction and OCR

**Phase:** Days 11–15  
**Project:** IT Simplera Crop Disease Assistant  
**Scope:** text extraction from approved agricultural PDFs and scanned-page OCR preparation for rice, wheat, and cotton.

## Scope boundary

This phase processes PDF documents. It does not classify crop photographs, train image models, or diagnose disease from images. OCR is used only to read scanned pages of source documents.

## Day 11: Native PDF extraction and scan detection

The first implementation is in `scripts/pdf_ingest.py`.

- Extracts native text page by page using PyMuPDF.
- Flags a page for OCR when it has fewer than 50 non-whitespace characters.
- Records source ID, original filename, SHA-256, page number, crop, disease IDs, source tier, year, and access date.
- Writes one JSON object per page to JSONL.
- Does not silently run OCR. OCR is the next step (Day 12).

### Setup (Windows PowerShell)

From the repository root:

```powershell
py -3.11 -m venv .venv-week3
.\.venv-week3\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r week-3/requirements-dev.txt
```

### Run Day 11

Use a PDF that you are permitted to process and its exact source ID from the Week 2 source register:

```powershell
python week-3/scripts/pdf_ingest.py "path\to\source.pdf" --source-id "SOURCE-ID" --crop wheat --diseases W1 W2 --tier T1 --year 2024 --access-date 2026-11-29
```

Default output:

```text
week-3/data/extracted/pages.jsonl
```

Do not invent source IDs or metadata. Omit optional flags when the register does not provide the value.

### Tests

```powershell
cd week-3
python -m pytest
python -m ruff check scripts tests
cd ..
```

## Day 11 acceptance

- [x] Native PDF text extraction implemented.
- [x] Scan detector uses the brief's fewer-than-50-character threshold.
- [x] Per-page source and page metadata included.
- [x] JSONL output implemented.
- [ ] Run against a permitted real PDF and inspect the output.
- [ ] Run tests locally and record actual results.

## Days 12–15

- Day 12: Tesseract 5 English/Urdu OCR, OpenCV preprocessing, per-page confidence, and manual review below 60%.
- Day 13: ftfy, Unicode NFKC, hyphenation, repeated headers/footers, and Urdu character normalization.
- Day 14: table extraction with pdfplumber/Camelot, exact SHA-256 duplicate detection, and near-duplicate review flags above 0.90 Jaccard similarity.
- Day 15: manually transcribed sample pages and character error rate (CER) report. Targets: native text CER at most 5%, OCR CER at most 15%.

Week 3 is not complete until the actual OCR report, cleaning/table/dedup tests, sampled CER measurements, and phase review are evidenced. Never invent accuracy results.
