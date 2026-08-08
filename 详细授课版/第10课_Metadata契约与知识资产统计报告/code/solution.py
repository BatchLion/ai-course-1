"""第10课：Metadata 准入检查与可复算知识资产画像。"""

from __future__ import annotations

import json
from statistics import median, quantiles


ALLOWED_ACCESS = {"public", "internal", "restricted"}


def profile(chunks: list[dict], expected_docs: set[str]) -> dict:
    if not chunks:
        raise ValueError("no chunks to profile")
    if not expected_docs:
        raise ValueError("expected_docs must not be empty")
    lengths = sorted(len(chunk["text"]) for chunk in chunks)
    deciles = quantiles(lengths, n=10, method="inclusive")
    covered = {chunk["doc_id"] for chunk in chunks}
    invalid = [
        chunk["chunk_id"]
        for chunk in chunks
        if chunk.get("metadata", {}).get("access_level") not in ALLOWED_ACCESS
    ]
    access_counts = {level: 0 for level in sorted(ALLOWED_ACCESS)}
    for chunk in chunks:
        level = chunk.get("metadata", {}).get("access_level")
        if level in access_counts:
            access_counts[level] += 1
    return {
        "access_counts": access_counts,
        "count": len(chunks),
        "document_coverage": round(len(covered & expected_docs) / len(expected_docs), 3),
        "invalid_access_chunk_ids": invalid,
        "p10": deciles[0],
        "p50": median(lengths),
        "p90": deciles[8],
    }


def admission_list(chunks: list[dict]) -> list[str]:
    return [
        chunk["chunk_id"]
        for chunk in chunks
        if chunk.get("metadata", {}).get("access_level") in ALLOWED_ACCESS
    ]


def build_report() -> dict:
    chunks = [
        {"chunk_id": "c1", "doc_id": "d1", "text": "退款材料", "metadata": {"access_level": "public"}},
        {
            "chunk_id": "c2",
            "doc_id": "d1",
            "text": "退款审核通常需要两个工作日",
            "metadata": {"access_level": "public"},
        },
        {"chunk_id": "c3", "doc_id": "d2", "text": "发票修改", "metadata": {"access_level": "internal"}},
        {"chunk_id": "c4", "doc_id": "d3", "text": "缺少权限", "metadata": {}},
    ]
    return {
        "admitted_chunk_ids": admission_list(chunks),
        "profile": profile(chunks, {"d1", "d2", "d3", "d4"}),
    }


def main() -> None:
    print(json.dumps(build_report(), ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
