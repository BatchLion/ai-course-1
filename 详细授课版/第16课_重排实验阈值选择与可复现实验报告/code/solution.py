"""第16课：可复现实验、RRF 融合、P95 与回归门。"""

from __future__ import annotations

import hashlib
import json
import math
from statistics import fmean


FROZEN_KEYS = ("dataset_version", "index_version", "model", "seed", "test_ids")


def config_hash(config: dict[str, object]) -> str:
    payload = json.dumps(
        config,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]


def validate_comparable(baseline: dict[str, object], candidate: dict[str, object]) -> None:
    missing = [
        f"{side}.{key}"
        for side, config in (("baseline", baseline), ("candidate", candidate))
        for key in FROZEN_KEYS
        if key not in config or config[key] is None
    ]
    if missing:
        raise ValueError(f"missing frozen experiment fields: {', '.join(missing)}")
    drift = [key for key in FROZEN_KEYS if baseline.get(key) != candidate.get(key)]
    if drift:
        raise ValueError(f"frozen experiment fields differ: {', '.join(drift)}")
    test_ids = baseline["test_ids"]
    if not isinstance(test_ids, list) or not test_ids or len(test_ids) != len(set(test_ids)):
        raise ValueError("test_ids must be a non-empty unique list")
    config_hash(baseline)
    config_hash(candidate)


def reciprocal_rank_fusion(rankings: list[list[str]], constant: int = 60) -> list[str]:
    if constant <= 0 or not rankings:
        raise ValueError("rankings and a positive constant are required")
    scores: dict[str, float] = {}
    for ranking in rankings:
        if len(ranking) != len(set(ranking)):
            raise ValueError("each ranking must contain unique ids")
        for rank, item_id in enumerate(ranking, start=1):
            scores[item_id] = scores.get(item_id, 0.0) + 1.0 / (constant + rank)
    return sorted(scores, key=lambda item_id: (-scores[item_id], item_id))


def nearest_rank_percentile(values: list[int], percentile: float) -> int:
    if not values or not 0 < percentile <= 1:
        raise ValueError("non-empty values and percentile in (0, 1] are required")
    ordered = sorted(values)
    return ordered[math.ceil(percentile * len(ordered)) - 1]


def summarize(rows: list[dict[str, object]]) -> dict[str, float | int]:
    if not rows or len({row["case_id"] for row in rows}) != len(rows):
        raise ValueError("rows must be non-empty and case_id unique")
    high_risk = [row for row in rows if row["slice"] == "high_risk"]
    if not high_risk:
        raise ValueError("required slice is empty: high_risk")
    return {
        "citation_support_rate": round(fmean(bool(row["citation_supported"]) for row in rows), 6),
        "high_risk_citation_rate": round(
            fmean(bool(row["citation_supported"]) for row in high_risk), 6
        ),
        "p95_latency_ms": nearest_rank_percentile([int(row["latency_ms"]) for row in rows], 0.95),
        "recall_rate": round(fmean(bool(row["retrieval_hit"]) for row in rows), 6),
    }


def regression_gate(
    baseline_rows: list[dict[str, object]],
    candidate_rows: list[dict[str, object]],
    *,
    min_high_risk_citation: float = 0.95,
    max_p95_latency_ms: int = 250,
    max_recall_drop: float = 0.01,
) -> dict[str, object]:
    if [row["case_id"] for row in baseline_rows] != [row["case_id"] for row in candidate_rows]:
        raise ValueError("paired case_id order must be identical")
    if [(row["case_id"], row["slice"]) for row in baseline_rows] != [
        (row["case_id"], row["slice"]) for row in candidate_rows
    ]:
        raise ValueError("registered slice membership must be identical")
    baseline = summarize(baseline_rows)
    candidate = summarize(candidate_rows)
    reasons: list[str] = []
    if candidate["recall_rate"] < baseline["recall_rate"] - max_recall_drop:
        reasons.append("RECALL_REGRESSION")
    if candidate["high_risk_citation_rate"] < min_high_risk_citation:
        reasons.append("HIGH_RISK_CITATION_BELOW_GATE")
    if candidate["p95_latency_ms"] > max_p95_latency_ms:
        reasons.append("P95_LATENCY_ABOVE_SLA")
    return {
        "baseline": baseline,
        "candidate": candidate,
        "passed": not reasons,
        "reasons": reasons,
    }


def demo_rows(mode: str) -> list[dict[str, object]]:
    candidate = mode == "candidate"
    latencies = [95, 120, 145, 180, 210] if candidate else [70, 90, 110, 130, 160]
    hits = [True, True, True, True, True] if candidate else [True, True, False, True, True]
    return [
        {
            "case_id": f"q{index + 1}",
            "citation_supported": True,
            "latency_ms": latency,
            "retrieval_hit": hit,
            "slice": "high_risk" if index in (0, 3) else "standard",
        }
        for index, (latency, hit) in enumerate(zip(latencies, hits))
    ]


def main() -> None:
    frozen = {
        "dataset_version": "rag-eval-v1",
        "index_version": "chunks-v3",
        "model": "mock-llm-v1",
        "seed": 17,
        "test_ids": ["q1", "q2", "q3", "q4", "q5"],
    }
    baseline_config = {**frozen, "retrieval_mode": "dense"}
    candidate_config = {**frozen, "retrieval_mode": "hybrid_rerank"}
    validate_comparable(baseline_config, candidate_config)
    output = {
        "config_hashes": {
            "baseline": config_hash(baseline_config),
            "candidate": config_hash(candidate_config),
        },
        "gate": regression_gate(demo_rows("baseline"), demo_rows("candidate")),
        "rrf_top3": reciprocal_rank_fusion(
            [["policy-7", "faq-2", "guide-9"], ["faq-2", "policy-7", "manual-4"]]
        )[:3],
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
