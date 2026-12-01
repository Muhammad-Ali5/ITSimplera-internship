"""OCR scanned PDF pages with Tesseract and OpenCV."""

from __future__ import annotations

import argparse
import json
import shutil
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import cv2
import fitz
import pytesseract
from pytesseract import Output

from scripts.pdf_ingest import needs_ocr, sha256_file


@dataclass(frozen=True)
class OCRPage:
    source_id: str
    source_file: str
    file_sha256: str
    page_number: int
    extracted_text: str
    extraction_method: str
    confidence: float | None
    manual_review: bool
    crop: str | None
    diseases: list[str]
    tier: str | None
    year: int | None
    access_date: str


def preprocess_page(page: fitz.Page, dpi: int = 300):
    """Render a PDF page and prepare a clean grayscale image for OCR."""
    if dpi < 100 or dpi > 600:
        raise ValueError("dpi must be between 100 and 600")
    pixmap = page.get_pixmap(matrix=fitz.Matrix(dpi / 72, dpi / 72), alpha=False)
    import numpy as np

    image = np.frombuffer(pixmap.samples, dtype=np.uint8)
    image = image.reshape(pixmap.height, pixmap.width, pixmap.n)
    if pixmap.n == 4:
        image = cv2.cvtColor(image, cv2.COLOR_RGBA2GRAY)
    else:
        image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    denoised = cv2.medianBlur(image, 3)
    return cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 11
    )


def recognize_image(image, language: str = "eng+urd", minimum_confidence: float = 60.0):
    """Return OCR text, mean word confidence, and review flag."""
    data = pytesseract.image_to_data(
        image, lang=language, config="--oem 3 --psm 6", output_type=Output.DICT
    )
    valid = []
    for raw in data["conf"]:
        try:
            score = float(raw)
        except (TypeError, ValueError):
            continue
        if score >= 0:
            valid.append(score)
    confidence = sum(valid) / len(valid) if valid else 0.0
    text = pytesseract.image_to_string(
        image, lang=language, config="--oem 3 --psm 6"
    ).strip()
    return text, round(confidence, 2), confidence < minimum_confidence


def run_ocr(
    pdf_path: Path,
    source_id: str,
    *,
    language: str = "eng+urd",
    crop: str | None = None,
    diseases: list[str] | None = None,
    tier: str | None = None,
    year: int | None = None,
    access_date: str | None = None,
    dpi: int = 300,
    minimum_confidence: float = 60.0,
    force_all_pages: bool = False,
) -> list[OCRPage]:
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF file not found: {path}")
    if not source_id.strip():
        raise ValueError("source_id must not be empty")
    if not shutil.which("tesseract") and not Path(
        pytesseract.pytesseract.tesseract_cmd
    ).is_file():
        raise RuntimeError(
            "Tesseract was not found. Add its installation folder to PATH "
            "or use --tesseract-cmd."
        )
    available = set(pytesseract.get_languages(config=""))
    requested = set(language.split("+"))
    missing = requested - available
    if missing:
        raise RuntimeError(
            f"Tesseract language data missing: {', '.join(sorted(missing))}"
        )

    digest = sha256_file(path)
    records = []
    with fitz.open(path) as document:
        for index, page in enumerate(document):
            native_text = page.get_text("text") or ""
            if not force_all_pages and not needs_ocr(native_text):
                records.append(
                    OCRPage(
                        source_id, path.name, digest, index + 1, native_text,
                        "native_pdf_text", None, False, crop, diseases or [], tier,
                        year, access_date or date.today().isoformat()
                    )
                )
                continue
            image = preprocess_page(page, dpi=dpi)
            text, confidence, review = recognize_image(
                image, language=language, minimum_confidence=minimum_confidence
            )
            records.append(
                OCRPage(
                    source_id, path.name, digest, index + 1, text, "tesseract_ocr",
                    confidence, review, crop, diseases or [], tier, year,
                    access_date or date.today().isoformat()
                )
            )
    return records


def write_jsonl(records: list[OCRPage], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as stream:
        for record in records:
            stream.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="OCR scanned pages in an agricultural PDF.")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--source-id", required=True)
    parser.add_argument("--output", type=Path, default=Path("data/extracted/ocr_pages.jsonl"))
    parser.add_argument("--language", default="eng+urd")
    parser.add_argument("--tesseract-cmd", type=Path)
    parser.add_argument("--crop")
    parser.add_argument("--diseases", nargs="*", default=[])
    parser.add_argument("--tier", choices=["T1", "T2", "T3", "T4"])
    parser.add_argument("--year", type=int)
    parser.add_argument("--access-date")
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--minimum-confidence", type=float, default=60.0)
    parser.add_argument("--all-pages", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = str(args.tesseract_cmd)
        records = run_ocr(
            args.pdf, args.source_id, language=args.language, crop=args.crop,
            diseases=args.diseases, tier=args.tier, year=args.year,
            access_date=args.access_date, dpi=args.dpi,
            minimum_confidence=args.minimum_confidence,
            force_all_pages=args.all_pages,
        )
        write_jsonl(records, args.output)
    except (FileNotFoundError, RuntimeError, ValueError, pytesseract.TesseractNotFoundError) as exc:
        print(f"ERROR: {exc}")
        return 1
    reviewed = sum(record.manual_review for record in records)
    print(f"Pages processed: {len(records)}")
    print(f"Pages requiring manual review: {reviewed}")
    print(f"JSONL written: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
