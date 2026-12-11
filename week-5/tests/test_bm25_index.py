from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bm25_index import BM25Index

def test_bm25_returns_relevant_document_and_round_trips(tmp_path):
    records = [{"chunk_id":"a","text":"rice blast fungal leaf lesions","source_id":"S1"},
               {"chunk_id":"b","text":"cotton root rot root symptoms","source_id":"S2"}]
    index = BM25Index(records)
    assert index.search("rice blast")[0]["chunk_id"] == "a"
    path = tmp_path / "bm25.json"
    index.save(path)
    assert BM25Index.load(path).search("cotton root")[0]["chunk_id"] == "b"

def test_bm25_empty_records_rejected():
    try: BM25Index([])
    except ValueError: return
    raise AssertionError("Expected empty index rejection")
