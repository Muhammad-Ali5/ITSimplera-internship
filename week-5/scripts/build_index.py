"""Build provenance-aware JSONL and optional Chroma indexes from approved page records."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from chunker import chunk_record
from bm25_index import BM25Index

def load_pages(path: Path) -> list[dict]:
    records = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        item = json.loads(line)
        if not isinstance(item, dict):
            raise ValueError(f"Line {number} is not an object")
        if item.get("source_verified") is not True:
            raise ValueError(f"Line {number}: source_verified=true is required")
        if item.get("review_status") not in {"approved", "verified"}:
            raise ValueError(f"Line {number}: page review_status must be approved or verified")
        records.append(item)
    return records

def build(input_path: Path, output_dir: Path, use_chroma: bool = False) -> int:
    pages = load_pages(input_path)
    chunks = []
    for page in pages:
        for chunk in chunk_record(page):
            chunk.update({k: page[k] for k in ("crop", "disease_ids", "tier", "language", "year")
                          if page.get(k) is not None})
            chunks.append(chunk)
    if not chunks:
        raise ValueError("No approved text chunks were produced")
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "chunks.jsonl").write_text(
        "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in chunks), encoding="utf-8")
    BM25Index(chunks).save(output_dir / "bm25.json")
    if use_chroma:
        try:
            import chromadb
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise RuntimeError("Install week-5/requirements-indexing.txt to enable Chroma embeddings") from exc
        model = SentenceTransformer("intfloat/multilingual-e5-base")
        client = chromadb.PersistentClient(path=str(output_dir / "chroma"))
        collection = client.get_or_create_collection("crop_disease_chunks")
        for start in range(0, len(chunks), 64):
            batch = chunks[start:start + 64]
            vectors = model.encode(["passage: " + c["text"] for c in batch],
                                   normalize_embeddings=True).tolist()
            collection.upsert(
                ids=[c["chunk_id"] for c in batch],
                documents=[c["text"] for c in batch],
                embeddings=vectors,
                metadatas=[{k: str(c[k]) for k in
                    ("source_id", "source_file", "page_number", "heading", "crop", "disease_ids", "tier", "language", "year")
                    if k in c and c[k] is not None} for c in batch])
    return len(chunks)

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("week-5/indexes"))
    parser.add_argument("--chroma", action="store_true")
    args = parser.parse_args()
    try:
        count = build(args.input, args.output_dir, args.chroma)
    except (OSError, ValueError, json.JSONDecodeError, RuntimeError) as exc:
        print(f"ERROR: {exc}")
        return 1
    print(f"Chunks indexed: {count}")
    print(f"Output directory: {args.output_dir}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
