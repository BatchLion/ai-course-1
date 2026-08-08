"""第11课：指纹校验、先过滤后计分与稳定 Top-K。"""

from __future__ import annotations

import json
from math import isfinite


ALLOWED_ACCESS = {"public", "internal", "restricted"}
ALLOWED_FILTERS = {"category"}


def _matches(item: dict, access: str, metadata_filter: dict) -> bool:
    metadata = item.get("metadata", {})
    if metadata.get("access_level") != access:
        return False
    return all(metadata.get(key) == value for key, value in metadata_filter.items())


def search(
    index: dict,
    query: list[float],
    expected_source_hash: str,
    expected_config_hash: str,
    access: str,
    metadata_filter: dict | None = None,
    k: int = 3,
) -> dict:
    if index.get("source_hash") != expected_source_hash:
        raise ValueError("stale source index")
    if index.get("config_hash") != expected_config_hash:
        raise ValueError("stale config index")
    if k <= 0:
        raise ValueError("k must be positive")
    if not query or not all(isfinite(value) for value in query):
        raise ValueError("invalid query vector")
    if access not in ALLOWED_ACCESS:
        return {"results": [], "trace": {"candidates_after": 0, "candidates_before": len(index["items"])}}
    filters = metadata_filter or {}
    unknown = set(filters) - ALLOWED_FILTERS
    if unknown:
        raise ValueError(f"unsupported filters: {sorted(unknown)}")
    candidates = [item for item in index["items"] if _matches(item, access, filters)]
    scored = []
    for item in candidates:
        vector = item["vector"]
        if len(vector) != len(query) or not all(isfinite(value) for value in vector):
            raise ValueError(f"invalid vector: {item['chunk_id']}")
        score = sum(a * b for a, b in zip(query, vector))
        scored.append({"chunk_id": item["chunk_id"], "score": round(score, 3)})
    ranked = sorted(scored, key=lambda row: (-row["score"], row["chunk_id"]))[:k]
    return {
        "results": ranked,
        "trace": {"candidates_after": len(candidates), "candidates_before": len(index["items"])},
    }


def demo_index() -> dict:
    return {
        "config_hash": "config-v1",
        "items": [
            {
                "chunk_id": "public-a",
                "metadata": {"access_level": "public", "category": "faq"},
                "vector": [1.0, 0.0],
            },
            {
                "chunk_id": "public-b",
                "metadata": {"access_level": "public", "category": "faq"},
                "vector": [0.8, 0.2],
            },
            {
                "chunk_id": "internal-bad",
                "metadata": {"access_level": "internal", "category": "faq"},
                "vector": [float("nan")],
            },
        ],
        "source_hash": "source-v1",
    }


def main() -> None:
    output = search(demo_index(), [1.0, 0.0], "source-v1", "config-v1", "public", {"category": "faq"})
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
