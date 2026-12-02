"""Extract PDF tables into JSONL and readable Markdown."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pdfplumber


def extract_tables(pdf_path: Path, source_id: str) -> list[dict]:
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF file not found: {path}")
    if not source_id.strip():
        raise ValueError("source_id must not be empty")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    output = []
    with pdfplumber.open(path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            for table_index, table in enumerate(page.extract_tables() or [], start=1):
                rows = [
                    [cell.strip() if isinstance(cell, str) else "" for cell in row]
                    for row in table
                ]
                rows = [row for row in rows if any(row)]
                if rows:
                    output.append({
                        "source_id": source_id,
                        "source_file": path.name,
                        "file_sha256": digest,
                        "page_number": page_number,
                        "table_number": table_index,
                        "rows": rows,
                    })
    return output


def to_markdown(table: dict) -> str:
    rows = table["rows"]
    width = max(len(row) for row in rows)
    normalized = [row + [""] * (width - len(row)) for row in rows]
    header = normalized[0]
    separator = ["---"] * width
    body = normalized[1:] if len(normalized) > 1 else []
    heading = (
        f"### {table['source_file']} | Page {table['page_number']} "
        f"| Table {table['table_number']}"
    )
    lines = [
        heading,
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(separator) + " |",
    ]
    lines.extend("| " + " | ".join(row) + " |" for row in body)
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract tables from a PDF.")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--source-id", required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("data/extracted/tables"))
    args = parser.parse_args()
    try:
        tables = extract_tables(args.pdf, args.source_id)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 1
    args.output_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.output_dir / "tables.jsonl"
    md_path = args.output_dir / "tables.md"
    with json_path.open("w", encoding="utf-8", newline="\n") as stream:
        for table in tables:
            stream.write(json.dumps(table, ensure_ascii=False) + "\n")
    md_path.write_text("\n\n".join(to_markdown(table) for table in tables), encoding="utf-8")
    print(f"Tables extracted: {len(tables)}")
    print(f"JSONL: {json_path}")
    print(f"Markdown: {md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
