"""Dependency-free feature hashing, cosine search, and a transparent reranker.

The vectors in this module are hashed bag-of-words features, not semantic model
embeddings. They exist so retrieval mechanics can be taught fully offline.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
import re
from typing import Iterable

from .documents import Chunk


TOKEN_PATTERN = re.compile(r"[\u4e00-\u9fff]|[A-Za-z0-9_]+")


def tokens(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_PATTERN.findall(text)]


def hashed_bow_vector(text: str, dimensions: int = 64) -> list[float]:
    if dimensions <= 0:
        raise ValueError("dimensions must be positive")
    vector = [0.0] * dimensions
    for token in tokens(text):
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        bucket = int.from_bytes(digest[:4], "big") % dimensions
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[bucket] += sign
    norm = math.sqrt(sum(value * value for value in vector))
    return [value / norm for value in vector] if norm else vector


def hashed_embedding(text: str, dimensions: int = 64) -> list[float]:
    """Backward-compatible classroom alias for :func:`hashed_bow_vector`."""

    return hashed_bow_vector(text, dimensions)


def cosine(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        raise ValueError("vectors must have equal length")
    return sum(x * y for x, y in zip(a, b))


@dataclass(frozen=True)
class SearchResult:
    chunk: Chunk
    vector_score: float
    lexical_score: float = 0.0
    final_score: float = 0.0


class VectorStore:
    def __init__(self, dimensions: int = 64) -> None:
        self.dimensions = dimensions
        self._rows: list[tuple[Chunk, list[float]]] = []

    def add(self, chunks: Iterable[Chunk]) -> None:
        for chunk in chunks:
            self._rows.append((chunk, hashed_embedding(chunk.text, self.dimensions)))

    def search(self, query: str, top_k: int = 3) -> list[SearchResult]:
        if top_k <= 0:
            return []
        query_vector = hashed_embedding(query, self.dimensions)
        results = [
            SearchResult(chunk=chunk, vector_score=cosine(query_vector, vector))
            for chunk, vector in self._rows
        ]
        return sorted(results, key=lambda result: result.vector_score, reverse=True)[:top_k]

    def save(self, path: str | Path) -> None:
        payload = {
            "dimensions": self.dimensions,
            "rows": [
                {"chunk": asdict(chunk), "vector": vector}
                for chunk, vector in self._rows
            ],
        }
        Path(path).write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "VectorStore":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        store = cls(int(payload["dimensions"]))
        for row in payload["rows"]:
            store._rows.append((Chunk(**row["chunk"]), [float(x) for x in row["vector"]]))
        return store


def rerank(query: str, results: list[SearchResult], lexical_weight: float = 0.35) -> list[SearchResult]:
    if not 0 <= lexical_weight <= 1:
        raise ValueError("lexical_weight must be between 0 and 1")
    query_tokens = set(tokens(query))
    ranked: list[SearchResult] = []
    for result in results:
        chunk_tokens = set(tokens(result.chunk.text))
        lexical = len(query_tokens & chunk_tokens) / max(len(query_tokens), 1)
        final = (1 - lexical_weight) * result.vector_score + lexical_weight * lexical
        ranked.append(
            SearchResult(
                chunk=result.chunk,
                vector_score=result.vector_score,
                lexical_score=lexical,
                final_score=final,
            )
        )
    return sorted(ranked, key=lambda item: item.final_score, reverse=True)
