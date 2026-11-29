"""Extract native PDF text and identify pages that require OCR.

OCR is deliberately not performed in this Day 11 module. Pages with fewer than
50 extractable characters are marked for the Day 12 OCR pipeline.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

MIN_NATIVE_CHARACTERS = 50


@dataclass(frozen=True)
class PageExtraction:
    """Text and provenance captured from one PDF page."""

    source_id: str
    source_file: str
    file_sha256: str
    page_number: int
    extracted_text: str
    character_count: int
    extraction_method: str
    requires_ocr: bool
    crop: str | None = None
    diseases: tuple[str, ...] = ()
    tier: str | None = None
    year: int | None = None
    access_date: str | None = None


def sha256_file(path: Path) -> str:
    """Return the SHA-256 digest of a file without loading it all into memory."""
    digest = hashlib.sha256()
    with path.open("rb") as file_obj:
        for block in iter(lambda: file_obj.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def needs_ocr(text: str, minimum_characters: int = MIN_NATIVE_CHARACTERS) -> bool:
    """A page needs OCR when its extractable text is below the configured limit."""
    if minimum_characters < 0:
        raise ValueError("minimum_characters cannot be negative")
    return len((text or "").strip()) < minimum_characters


def extract_pdf(
    pdf_path: Path,
    source_id: str,
    *,
    crop: str | None = None,
    diseases: tuple[str, ...] = (),
    tier: str | None = None,
    year: int | None = None,
    access_date: str | None = None,
    minimum_characters: int = MIN_NATIVE_CHARACTERS,
) -> list[PageExtraction]:
    """Extract each page and retain source/page metadata."""
    try:
        import fitz
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError(
            "PyMuPDF is required. Install it with: pip install -r week-3/requirements.txt"
        ) from exc

    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF file not found: {path}")
    if not source_id.strip():
        raise ValueError("source_id must not be empty")
    if minimum_characters < 0:
        raise ValueError("minimum_characters cannot be negative")

    file_hash = sha256_file(path)
    results: list[PageExtraction] = []
    with fitz.open(path) as document:
        for index, page in enumerate(document):
            text = page.get_text("text") or ""
            character_count = len(text.strip())
            use_ocr = needs_ocr(text, minimum_characters)
            results.append(
                PageExtraction(
                    source_id=source_id,
                    source_file=path.name,
                    file_sha256=file_hash,
                    page_number=index + 1,
                    extracted_text=text,
                    character_count=character_count,
                    extraction_method="native_pdf_text",
                    requires_ocr=use_ocr,
                    crop=crop,
                    diseases=diseases,
                    tier=tier,
                    year=year,
                    access_date=access_date or date.today().isoformat(),
                )
            )
    return results


def write_jsonl(records: list[PageExtraction], output_path: Path) -> None:
    """Write one page record per JSONL line."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as output_file:
        for record in records:
            output_file.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract native PDF text and flag scanned pages for OCR."
    )
    parser.add_argument("pdf", type=Path, help="Path to the source PDF")
    parser.add_argument("--source-id", required=True, help="ID from the Week 2 source register")
    parser.add_argument("--output", type=Path, default=Path("data/extracted/pages.jsonl"))
    parser.add_argument("--crop", help="Canonical crop name, if known")
    parser.add_argument("--diseases", nargs="*", default=[], help="Disease IDs, e.g. W2 R1")
    parser.add_argument("--tier", choices=["T1", "T2", "T3", "T4"])
    parser.add_argument("--year", type=int)
    parser.add_argument("--access-date", help="YYYY-MM-DD; defaults to today's date")
    parser.add_argument("--minimum-characters", type=int, default=MIN_NATIVE_CHARACTERS)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        records = extract_pdf(
            args.pdf,
            args.source_id,
            crop=args.crop,
            diseases=tuple(args.diseases),
            tier=args.tier,
            year=args.year,
            access_date=args.access_date,
            minimum_characters=args.minimum_characters,
        )
        write_jsonl(records, args.output)
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 1

    flagged = sum(record.requires_ocr for record in records)
    print(f"Pages processed: {len(records)}")
    print(f"Pages requiring OCR: {flagged}")
    print(f"Page records written: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
