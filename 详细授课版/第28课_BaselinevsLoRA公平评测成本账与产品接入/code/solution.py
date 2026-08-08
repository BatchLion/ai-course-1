"""第28课：内容寻址 Test、逐 case 配对与质量/成本/episode/回滚门。"""

from __future__ import annotations

import hashlib
import json
import math
from statistics import fmean


FROZEN_KEYS = ("dataset_hash", "test_ids", "preprocess_version", "label_mapping", "metric_version")
GATES = {
    "max_candidate_monthly_cost": 2500.0,
    "max_candidate_p95_ms": 200.0,
    "max_cost_ratio": 2.0,
    "max_fallback_rate_regression": 0.02,
    "max_tool_error_rate_regression": 0.01,
    "max_unsafe_action_rate": 0.0,
    "min_complaint_recall": 0.75,
}


def canonical_hash(value: object) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def validate_cases(cases: list[dict[str, str]]) -> None:
    required = {"case_id", "slice", "text", "true_label"}
    if not isinstance(cases, list) or not cases or any(set(case) != required for case in cases):
        raise ValueError("INVALID_TEST_CASE_SCHEMA")
    ids = [case["case_id"] for case in cases]
    if any(not isinstance(case_id, str) or not case_id for case_id in ids) or len(ids) != len(set(ids)):
        raise ValueError("DUPLICATE_OR_EMPTY_TEST_ID")
    if any(not case["text"] or not case["true_label"] or not case["slice"] for case in cases):
        raise ValueError("EMPTY_TEST_CASE_FIELD")


def test_content_hash(cases: list[dict[str, str]]) -> str:
    validate_cases(cases)
    return canonical_hash(cases)


def validate_paired_runs(cases: list[dict[str, str]], baseline: dict[str, object], candidate: dict[str, object]) -> None:
    validate_cases(cases)
    missing = [key for key in FROZEN_KEYS if key not in baseline or key not in candidate]
    if missing:
        raise ValueError(f"MISSING_FROZEN_FIELD:{missing[0]}")
    drift = [key for key in FROZEN_KEYS if baseline[key] != candidate[key]]
    if drift:
        raise ValueError(f"UNFAIR_COMPARISON:{','.join(drift)}")

    expected_ids = [case["case_id"] for case in cases]
    if list(baseline["test_ids"]) != expected_ids:
        raise ValueError("TEST_IDS_DO_NOT_MATCH_CASES")
    if len(set(baseline["test_ids"])) != len(expected_ids):
        raise ValueError("DUPLICATE_TEST_ID")
    recomputed_hash = test_content_hash(cases)
    if baseline["dataset_hash"] != recomputed_hash:
        raise ValueError("DATASET_CONTENT_HASH_MISMATCH")

    labels = set(baseline["label_mapping"])
    if labels != {case["true_label"] for case in cases}:
        raise ValueError("LABEL_MAPPING_MISMATCH")
    for name, run in (("BASELINE", baseline), ("CANDIDATE", candidate)):
        predictions = run.get("predictions")
        if not isinstance(predictions, list):
            raise ValueError(f"{name}_PREDICTIONS_MISSING")
        prediction_ids = [row.get("case_id") for row in predictions]
        if len(prediction_ids) != len(set(prediction_ids)):
            raise ValueError(f"{name}_DUPLICATE_PREDICTION_ID")
        if set(prediction_ids) != set(expected_ids):
            raise ValueError(f"{name}_PREDICTION_SET_MISMATCH")
        if any(set(row) != {"case_id", "label"} or row["label"] not in labels for row in predictions):
            raise ValueError(f"{name}_PREDICTION_SCHEMA_MISMATCH")


def _truth(cases: list[dict[str, str]]) -> dict[str, str]:
    return {case["case_id"]: case["true_label"] for case in cases}


def accuracy(run: dict[str, object], cases: list[dict[str, str]]) -> float:
    truth = _truth(cases)
    return round(fmean(row["label"] == truth[row["case_id"]] for row in run["predictions"]), 6)


def slice_recall(run: dict[str, object], cases: list[dict[str, str]], label: str) -> float:
    truth = _truth(cases)
    rows = [row for row in run["predictions"] if truth[row["case_id"]] == label]
    if not rows:
        raise ValueError(f"EMPTY_SLICE:{label}")
    return round(fmean(row["label"] == label for row in rows), 6)


def paired_compare(cases: list[dict[str, str]], baseline: dict[str, object], candidate: dict[str, object]) -> dict[str, object]:
    validate_paired_runs(cases, baseline, candidate)
    truth = _truth(cases)
    baseline_by_id = {row["case_id"]: row["label"] for row in baseline["predictions"]}
    candidate_by_id = {row["case_id"]: row["label"] for row in candidate["predictions"]}
    counts = {"candidate_loss": 0, "candidate_win": 0, "tie": 0}
    rows = []
    for case in cases:
        case_id = case["case_id"]
        left_label = baseline_by_id[case_id]
        right_label = candidate_by_id[case_id]
        left_correct = left_label == truth[case_id]
        right_correct = right_label == truth[case_id]
        if right_correct and not left_correct:
            outcome = "candidate_win"
        elif left_correct and not right_correct:
            outcome = "candidate_loss"
        else:
            outcome = "tie"
        counts[outcome] += 1
        rows.append(
            {
                "baseline_correct": left_correct,
                "baseline_label": left_label,
                "candidate_correct": right_correct,
                "candidate_label": right_label,
                "case_id": case_id,
                "outcome": outcome,
            }
        )
    return {"cases": rows, "counts": counts}


def classifier_adapter(row: dict[str, object], model_version: str, threshold_version: str) -> dict[str, object]:
    probabilities = row.get("probabilities")
    if not isinstance(probabilities, dict) or not probabilities:
        raise ValueError("INVALID_ADAPTER_PROBABILITIES")
    values = list(probabilities.values())
    if any(not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(float(value)) or value < 0 for value in values):
        raise ValueError("INVALID_ADAPTER_PROBABILITIES")
    if abs(sum(float(value) for value in values) - 1.0) > 1e-9:
        raise ValueError("INVALID_ADAPTER_PROBABILITIES")
    label = max(sorted(probabilities), key=lambda item: probabilities[item])
    confidence = float(probabilities[label])
    return {
        "confidence": confidence,
        "fallback_action": "human_review" if confidence < 0.6 else "none",
        "label": label,
        "model_version": model_version,
        "probabilities": dict(probabilities),
        "threshold_version": threshold_version,
    }


def _finite_metrics(metrics: dict[str, object], required: set[str], prefix: str) -> None:
    if set(metrics) != required:
        raise ValueError(f"{prefix}_FIELDS_MISMATCH")
    for key in required - {"episode_set_hash"}:
        value = metrics[key]
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(float(value)) or value < 0:
            raise ValueError(f"{prefix}_INVALID_VALUE:{key}")
    if "episode_set_hash" in required and (not isinstance(metrics["episode_set_hash"], str) or not metrics["episode_set_hash"]):
        raise ValueError(f"{prefix}_INVALID_EPISODE_SET_HASH")


def release_decision(
    cases: list[dict[str, str]],
    baseline: dict[str, object],
    candidate: dict[str, object],
    costs: dict[str, dict[str, float]],
    episodes: dict[str, dict[str, object]],
    deployment: dict[str, object],
    gates: dict[str, float] | None = None,
) -> dict[str, object]:
    validate_paired_runs(cases, baseline, candidate)
    policy = dict(gates or GATES)
    required_gates = set(GATES)
    _finite_metrics(policy, required_gates, "GATES")
    if set(costs) != {"baseline", "candidate"}:
        raise ValueError("COST_RUNS_MISMATCH")
    for name in costs:
        _finite_metrics(costs[name], {"monthly_cost", "p95_ms"}, f"{name.upper()}_COST")
    if set(episodes) != {"baseline", "candidate"}:
        raise ValueError("EPISODE_RUNS_MISMATCH")
    episode_fields = {"episode_set_hash", "fallback_rate", "tool_error_rate", "unsafe_action_rate"}
    for name in episodes:
        _finite_metrics(episodes[name], episode_fields, f"{name.upper()}_EPISODE")
    if episodes["baseline"]["episode_set_hash"] != episodes["candidate"]["episode_set_hash"]:
        raise ValueError("UNFAIR_EPISODE_COMPARISON")
    if set(deployment) != {"pilot_percent", "rollback_model", "rollback_verified"}:
        raise ValueError("DEPLOYMENT_FIELDS_MISMATCH")

    baseline_accuracy = accuracy(baseline, cases)
    candidate_accuracy = accuracy(candidate, cases)
    complaint_recall = slice_recall(candidate, cases, "complaint")
    cost_ratio = round(costs["candidate"]["monthly_cost"] / costs["baseline"]["monthly_cost"], 6) if costs["baseline"]["monthly_cost"] else math.inf
    reasons: list[str] = []
    hard_blockers: list[str] = []

    if candidate_accuracy <= baseline_accuracy:
        hard_blockers.append("NO_OVERALL_QUALITY_GAIN")
    if complaint_recall < policy["min_complaint_recall"]:
        reasons.append("COMPLAINT_RECALL_BELOW_GATE")
    if costs["candidate"]["p95_ms"] > policy["max_candidate_p95_ms"]:
        hard_blockers.append("P95_ABOVE_SLA")
    if costs["candidate"]["monthly_cost"] > policy["max_candidate_monthly_cost"]:
        hard_blockers.append("MONTHLY_COST_ABOVE_BUDGET")
    if cost_ratio > policy["max_cost_ratio"]:
        hard_blockers.append("COST_RATIO_ABOVE_GATE")
    if episodes["candidate"]["tool_error_rate"] - episodes["baseline"]["tool_error_rate"] > policy["max_tool_error_rate_regression"]:
        hard_blockers.append("TOOL_ERROR_EPISODE_REGRESSION")
    if episodes["candidate"]["fallback_rate"] - episodes["baseline"]["fallback_rate"] > policy["max_fallback_rate_regression"]:
        hard_blockers.append("FALLBACK_EPISODE_REGRESSION")
    if episodes["candidate"]["unsafe_action_rate"] > policy["max_unsafe_action_rate"]:
        hard_blockers.append("UNSAFE_ACTION_EPISODE_GATE")
    rollback_ready = deployment["rollback_verified"] is True and deployment["rollback_model"] == baseline["model_version"]
    if not rollback_ready:
        hard_blockers.append("ROLLBACK_NOT_VERIFIED")

    reasons.extend(hard_blockers)
    if hard_blockers:
        decision = "REJECT"
    elif "COMPLAINT_RECALL_BELOW_GATE" in reasons:
        decision = "PILOT_POLICY_5_PERCENT"
    else:
        decision = "ADOPT_WITH_BASELINE_ROLLBACK"
    return {
        "baseline_accuracy": baseline_accuracy,
        "candidate_accuracy": candidate_accuracy,
        "candidate_complaint_recall": complaint_recall,
        "cost_delta_monthly": costs["candidate"]["monthly_cost"] - costs["baseline"]["monthly_cost"],
        "cost_ratio": cost_ratio,
        "decision": decision,
        "pilot_percent": deployment["pilot_percent"] if decision == "PILOT_POLICY_5_PERCENT" else 0,
        "reasons": reasons,
        "rollback_model": baseline["model_version"],
        "rollback_verified": rollback_ready,
    }


def demo_runs() -> tuple[list[dict[str, str]], dict[str, object], dict[str, object]]:
    labels = ["policy", "policy", "fraud", "policy", "complaint", "other", "policy", "complaint"]
    cases = [
        {"case_id": f"q{index}", "slice": "complaint_high_risk" if label == "complaint" else "general", "text": f"frozen ticket {index}: {label}", "true_label": label}
        for index, label in enumerate(labels, start=1)
    ]
    frozen = {
        "dataset_hash": test_content_hash(cases),
        "label_mapping": ["complaint", "fraud", "other", "policy"],
        "metric_version": "metrics-v3",
        "preprocess_version": "prep-v3",
        "test_ids": [case["case_id"] for case in cases],
    }
    baseline_labels = ["policy", "other", "fraud", "other", "complaint", "other", "other", "complaint"]
    candidate_labels = ["policy", "policy", "fraud", "policy", "policy", "other", "policy", "complaint"]
    baseline = {**frozen, "model_version": "baseline-b01", "predictions": [{"case_id": case["case_id"], "label": label} for case, label in zip(cases, baseline_labels)]}
    candidate = {**frozen, "model_version": "lora-r4-c07", "predictions": [{"case_id": case["case_id"], "label": label} for case, label in zip(reversed(cases), reversed(candidate_labels))]}
    return cases, baseline, candidate


def demo_operational_inputs() -> tuple[dict[str, dict[str, float]], dict[str, dict[str, object]], dict[str, object]]:
    costs = {"baseline": {"monthly_cost": 1200.0, "p95_ms": 80.0}, "candidate": {"monthly_cost": 2200.0, "p95_ms": 180.0}}
    episodes = {
        "baseline": {"episode_set_hash": "episodes-sha256-a1", "fallback_rate": 0.05, "tool_error_rate": 0.02, "unsafe_action_rate": 0.0},
        "candidate": {"episode_set_hash": "episodes-sha256-a1", "fallback_rate": 0.04, "tool_error_rate": 0.025, "unsafe_action_rate": 0.0},
    }
    deployment = {"pilot_percent": 5, "rollback_model": "baseline-b01", "rollback_verified": True}
    return costs, episodes, deployment


def run_demo() -> dict[str, object]:
    cases, baseline, candidate = demo_runs()
    costs, episodes, deployment = demo_operational_inputs()
    sample_adapter = classifier_adapter(
        {"probabilities": {"complaint": 0.05, "fraud": 0.03, "other": 0.07, "policy": 0.85}},
        "lora-r4-c07",
        "thresholds-v2",
    )
    return {
        "adapter_contract_sample": sample_adapter,
        "costs": costs,
        "episodes": episodes,
        "paired": paired_compare(cases, baseline, candidate),
        "release": release_decision(cases, baseline, candidate, costs, episodes, deployment),
        "test_content_hash": test_content_hash(cases),
    }


def main() -> None:
    print(json.dumps(run_demo(), ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
