"""Small dependency-free BM25 index for local lexical retrieval."""
from __future__ import annotations
import json
import math
import re
from pathlib import Path
from typing import Any

TOKEN = re.compile(r"[\w]+", re.UNICODE)

def tokenize(text: str) -> list[str]:
    return TOKEN.findall(text.casefold())

class BM25Index:
    def __init__(self, records: list[dict[str, Any]], k1: float = 1.5, b: float = 0.75):
        if not records:
            raise ValueError("Cannot build BM25 index from zero records")
        self.records = records
        self.k1, self.b = k1, b
        self.docs = [tokenize(str(r.get("text", ""))) for r in records]
        if any(not doc for doc in self.docs):
            raise ValueError("Every indexed record must contain non-empty text")
        self.avgdl = sum(map(len, self.docs)) / len(self.docs)
        self.df: dict[str, int] = {}
        for doc in self.docs:
            for term in set(doc):
                self.df[term] = self.df.get(term, 0) + 1
        self.lengths = [len(doc) for doc in self.docs]

    def search(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        if top_k < 1:
            raise ValueError("top_k must be positive")
        terms = tokenize(query)
        scored = []
        n = len(self.docs)
        for i, doc in enumerate(self.docs):
            tf: dict[str, int] = {}
            for term in doc:
                tf[term] = tf.get(term, 0) + 1
            score = 0.0
            for term in terms:
                freq = tf.get(term, 0)
                if not freq:
                    continue
                df = self.df.get(term, 0)
                idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                denom = freq + self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avgdl)
                score += idf * freq * (self.k1 + 1) / denom
            if score > 0:
                scored.append((score, i))
        scored.sort(reverse=True)
        return [{**self.records[i], "score": score} for score, i in scored[:top_k]]

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"records": self.records, "k1": self.k1, "b": self.b},
                                   ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "BM25Index":
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(data["records"], data["k1"], data["b"])
