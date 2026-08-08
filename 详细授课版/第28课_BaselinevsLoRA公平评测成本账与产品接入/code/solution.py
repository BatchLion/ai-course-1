"""第28课：冻结配对 Test、关键 slice、成本账、统一 Adapter 与回滚决策。"""

from __future__ import annotations

import json
from statistics import fmean


FROZEN_KEYS = ("dataset_hash", "test_ids", "preprocess_version", "label_mapping", "metric_version")


def validate_paired_runs(baseline: dict[str, object], candidate: dict[str, object]) -> None:
    drift = [key for key in FROZEN_KEYS if baseline.get(key) != candidate.get(key)]
    if drift:
        raise ValueError(f"UNFAIR_COMPARISON:{','.join(drift)}")
    if list(baseline["test_ids"]) != [row["case_id"] for row in baseline["predictions"]]:
        raise ValueError("BASELINE_PREDICTION_ORDER_MISMATCH")
    if list(candidate["test_ids"]) != [row["case_id"] for row in candidate["predictions"]]:
        raise ValueError("CANDIDATE_PREDICTION_ORDER_MISMATCH")


def accuracy(run: dict[str, object], truth: dict[str, str]) -> float:
    return round(fmean(row["label"] == truth[row["case_id"]] for row in run["predictions"]), 6)


def slice_recall(run: dict[str, object], truth: dict[str, str], label: str) -> float:
    rows = [row for row in run["predictions"] if truth[row["case_id"]] == label]
    if not rows:
        raise ValueError(f"EMPTY_SLICE:{label}")
    return round(fmean(row["label"] == label for row in rows), 6)


def paired_compare(baseline: dict[str, object], candidate: dict[str, object], truth: dict[str, str]) -> dict[str, int]:
    validate_paired_runs(baseline, candidate)
    counts = {"candidate_loss": 0, "candidate_win": 0, "tie": 0}
    for left, right in zip(baseline["predictions"], candidate["predictions"]):
        gold = truth[left["case_id"]]
        left_correct = left["label"] == gold
        right_correct = right["label"] == gold
        if right_correct and not left_correct:
            counts["candidate_win"] += 1
        elif left_correct and not right_correct:
            counts["candidate_loss"] += 1
        else:
            counts["tie"] += 1
    return counts


def classifier_adapter(row: dict[str, object], model_version: str, threshold_version: str) -> dict[str, object]:
    probabilities = row["probabilities"]
    if not probabilities or abs(sum(float(value) for value in probabilities.values()) - 1.0) > 1e-9:
        raise ValueError("INVALID_ADAPTER_PROBABILITIES")
    label = max(sorted(probabilities), key=lambda item: probabilities[item])
    return {
        "fallback_action": "human_review" if max(probabilities.values()) < 0.6 else "none",
        "label": label,
        "model_version": model_version,
        "probabilities": probabilities,
        "threshold_version": threshold_version,
    }


def release_decision(
    baseline: dict[str, object],
    candidate: dict[str, object],
    truth: dict[str, str],
    costs: dict[str, dict[str, float]],
) -> dict[str, object]:
    validate_paired_runs(baseline, candidate)
    baseline_accuracy = accuracy(baseline, truth)
    candidate_accuracy = accuracy(candidate, truth)
    complaint_recall = slice_recall(candidate, truth, "complaint")
    reasons: list[str] = []
    if candidate_accuracy <= baseline_accuracy:
        reasons.append("NO_OVERALL_QUALITY_GAIN")
    if complaint_recall < 0.75:
        reasons.append("COMPLAINT_RECALL_BELOW_GATE")
    if costs["candidate"]["p95_ms"] > 200:
        reasons.append("P95_ABOVE_SLA")
    if "NO_OVERALL_QUALITY_GAIN" in reasons or "P95_ABOVE_SLA" in reasons:
        decision = "REJECT"
    elif "COMPLAINT_RECALL_BELOW_GATE" in reasons:
        decision = "PILOT_POLICY_5_PERCENT"
    else:
        decision = "ADOPT_WITH_BASELINE_ROLLBACK"
    return {
        "baseline_accuracy": baseline_accuracy,
        "candidate_accuracy": candidate_accuracy,
        "candidate_complaint_recall": complaint_recall,
        "decision": decision,
        "reasons": reasons,
        "rollback_model": baseline["model_version"],
    }


def demo_runs() -> tuple[dict[str, str], dict[str, object], dict[str, object]]:
    truth = {"q1": "policy", "q2": "policy", "q3": "fraud", "q4": "policy", "q5": "complaint", "q6": "other", "q7": "policy", "q8": "complaint"}
    frozen = {
        "dataset_hash": "test-sha256-200",
        "label_mapping": ["complaint", "fraud", "other", "policy"],
        "metric_version": "metrics-v2",
        "preprocess_version": "prep-v3",
        "test_ids": list(truth),
    }
    baseline_labels = ["policy", "other", "fraud", "other", "complaint", "other", "other", "complaint"]
    candidate_labels = ["policy", "policy", "fraud", "policy", "policy", "other", "policy", "complaint"]
    baseline = {**frozen, "model_version": "baseline-b01", "predictions": [{"case_id": case_id, "label": label} for case_id, label in zip(truth, baseline_labels)]}
    candidate = {**frozen, "model_version": "lora-r4-c07", "predictions": [{"case_id": case_id, "label": label} for case_id, label in zip(truth, candidate_labels)]}
    return truth, baseline, candidate


def main() -> None:
    truth, baseline, candidate = demo_runs()
    costs = {
        "baseline": {"monthly_cost": 1200.0, "p95_ms": 80.0},
        "candidate": {"monthly_cost": 2200.0, "p95_ms": 180.0},
    }
    sample_adapter = classifier_adapter(
        {"probabilities": {"complaint": 0.05, "fraud": 0.03, "other": 0.07, "policy": 0.85}},
        "lora-r4-c07",
        "thresholds-v2",
    )
    output = {
        "adapter_contract_sample": sample_adapter,
        "costs": costs,
        "paired": paired_compare(baseline, candidate, truth),
        "release": release_decision(baseline, candidate, truth, costs),
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
