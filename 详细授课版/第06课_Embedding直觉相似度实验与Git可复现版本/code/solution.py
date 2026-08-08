"""第06课：稳定 Hash 特征向量、余弦相似度和困难样例。"""

from __future__ import annotations

import hashlib
import json
import math
import re


TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_]+|[\u4e00-\u9fff]+")


def embed(text: str, dim: int = 32) -> list[float]:
    if dim <= 0:
        raise ValueError("dim must be positive")
    tokens = TOKEN_PATTERN.findall(text.lower())
    if not tokens:
        raise ValueError("empty feature vector")
    vector = [0.0] * dim
    for token in tokens:
        bucket = int(hashlib.sha256(token.encode("utf-8")).hexdigest()[:8], 16) % dim
        vector[bucket] += 1.0
    norm = math.sqrt(sum(value * value for value in vector))
    return [value / norm for value in vector]


def cosine(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("dimension mismatch")
    if not left:
        raise ValueError("vectors must not be empty")
    return sum(a * b for a, b in zip(left, right))


def rank(query: str, documents: list[dict], dim: int = 32) -> list[dict]:
    query_vector = embed(query, dim)
    rows = [
        {
            "doc_id": document["doc_id"],
            "score": round(cosine(query_vector, embed(document["text"], dim)), 3),
        }
        for document in documents
    ]
    return sorted(rows, key=lambda row: (-row["score"], row["doc_id"]))


def build_report() -> dict:
    documents = [
        {"doc_id": "d1", "text": "退款 所需 材料"},
        {"doc_id": "d2", "text": "退款 不需要 材料"},
        {"doc_id": "d3", "text": "发票 修改 抬头"},
    ]
    rows = rank("退款 材料", documents)
    return {
        "hard_negative": "d2",
        "ranking": rows,
        "top_ids": [row["doc_id"] for row in rows],
    }


def main() -> None:
    print(json.dumps(build_report(), ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
