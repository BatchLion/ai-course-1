"""第12课：Hit@K、MRR、重复率与每文档结果上限。"""

from __future__ import annotations

import json


def hit_at_k(ranked_doc_ids: list[str], expected: set[str], k: int) -> int:
    if k <= 0:
        raise ValueError("k must be positive")
    return int(any(doc_id in expected for doc_id in ranked_doc_ids[:k]))


def reciprocal_rank(ranked_doc_ids: list[str], expected: set[str]) -> float:
    for rank_value, doc_id in enumerate(ranked_doc_ids, start=1):
        if doc_id in expected:
            return 1.0 / rank_value
    return 0.0


def limit_per_document(ranking: list[dict], limit: int) -> list[dict]:
    if limit <= 0:
        raise ValueError("limit must be positive")
    counts: dict[str, int] = {}
    selected = []
    for row in ranking:
        doc_id = row["doc_id"]
        if counts.get(doc_id, 0) >= limit:
            continue
        selected.append(dict(row))
        counts[doc_id] = counts.get(doc_id, 0) + 1
    return selected


def duplicate_rate(ranking: list[dict], k: int) -> float:
    top = ranking[:k]
    if not top:
        return 0.0
    unique_docs = {row["doc_id"] for row in top}
    return round((len(top) - len(unique_docs)) / len(top), 3)


def evaluate(cases: list[dict], k: int, per_document_limit: int | None = None) -> dict:
    if not cases:
        raise ValueError("cases must not be empty")
    if k <= 0:
        raise ValueError("k must be positive")
    hits = []
    reciprocal_ranks = []
    duplicate_rates = []
    per_case = []
    for case in cases:
        ranking = case["ranking"]
        if per_document_limit is not None:
            ranking = limit_per_document(ranking, per_document_limit)
        doc_ids = [row["doc_id"] for row in ranking]
        hit = hit_at_k(doc_ids, set(case["expected"]), k)
        rr = reciprocal_rank(doc_ids, set(case["expected"]))
        rate = duplicate_rate(ranking, k)
        hits.append(hit)
        reciprocal_ranks.append(rr)
        duplicate_rates.append(rate)
        per_case.append({"case_id": case["case_id"], "hit": hit, "rr": round(rr, 3), "top_docs": doc_ids[:k]})
    return {
        "duplicate_rate": round(sum(duplicate_rates) / len(cases), 3),
        "hit_at_k": round(sum(hits) / len(cases), 3),
        "mrr": round(sum(reciprocal_ranks) / len(cases), 3),
        "per_case": per_case,
    }


def demo_cases() -> list[dict]:
    return [
        {
            "case_id": "q1",
            "expected": ["policy"],
            "ranking": [
                {"chunk_id": "f1", "doc_id": "faq"},
                {"chunk_id": "f2", "doc_id": "faq"},
                {"chunk_id": "f3", "doc_id": "faq"},
                {"chunk_id": "p1", "doc_id": "policy"},
                {"chunk_id": "g1", "doc_id": "guide"},
                {"chunk_id": "p2", "doc_id": "policy"},
            ],
        },
        {
            "case_id": "q2",
            "expected": ["guide"],
            "ranking": [
                {"chunk_id": "g2", "doc_id": "guide"},
                {"chunk_id": "g3", "doc_id": "guide"},
                {"chunk_id": "f4", "doc_id": "faq"},
                {"chunk_id": "g4", "doc_id": "guide"},
                {"chunk_id": "p3", "doc_id": "policy"},
            ],
        },
    ]


def main() -> None:
    cases = demo_cases()
    output = {"baseline": evaluate(cases, 5), "limited": evaluate(cases, 5, per_document_limit=2)}
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
