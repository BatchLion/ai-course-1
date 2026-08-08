"""第26课：交叉熵、逐类指标、类别阈值和产品动作。"""

from __future__ import annotations

import json
import math
from collections import Counter
from statistics import fmean


LABELS = ("refund", "complaint", "other")


def validate_samples(samples: list[dict[str, object]], labels: tuple[str, ...] = LABELS) -> None:
    if not samples:
        raise ValueError("SAMPLES_EMPTY")
    for sample in samples:
        probabilities = sample["probabilities"]
        if set(probabilities) != set(labels):
            raise ValueError("PROBABILITY_LABELS_MISMATCH")
        values = [float(probabilities[label]) for label in labels]
        if any(value < 0 or value > 1 for value in values) or not math.isclose(sum(values), 1.0, abs_tol=1e-9):
            raise ValueError("INVALID_PROBABILITY_DISTRIBUTION")
        if sample["true_label"] not in labels:
            raise ValueError("UNKNOWN_TRUE_LABEL")


def predicted_label(probabilities: dict[str, float], labels: tuple[str, ...] = LABELS) -> str:
    return max(labels, key=lambda label: probabilities[label])


def cross_entropy(samples: list[dict[str, object]]) -> float:
    validate_samples(samples)
    losses = [-math.log(float(sample["probabilities"][sample["true_label"]])) for sample in samples]
    return round(fmean(losses), 6)


def confusion(samples: list[dict[str, object]], labels: tuple[str, ...] = LABELS) -> dict[str, dict[str, int]]:
    validate_samples(samples, labels)
    matrix = {truth: {prediction: 0 for prediction in labels} for truth in labels}
    for sample in samples:
        prediction = predicted_label(sample["probabilities"], labels)
        matrix[sample["true_label"]][prediction] += 1
    return matrix


def classification_metrics(samples: list[dict[str, object]], labels: tuple[str, ...] = LABELS) -> dict[str, object]:
    matrix = confusion(samples, labels)
    per_class: dict[str, dict[str, float | int]] = {}
    correct = 0
    for label in labels:
        tp = matrix[label][label]
        fp = sum(matrix[truth][label] for truth in labels if truth != label)
        fn = sum(matrix[label][prediction] for prediction in labels if prediction != label)
        support = sum(matrix[label].values())
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[label] = {
            "f1": round(f1, 6),
            "precision": round(precision, 6),
            "recall": round(recall, 6),
            "support": support,
        }
        correct += tp
    return {
        "accuracy": round(correct / len(samples), 6),
        "macro_f1": round(fmean(float(per_class[label]["f1"]) for label in labels), 6),
        "per_class": per_class,
    }


def route_actions(samples: list[dict[str, object]], thresholds: dict[str, float]) -> dict[str, int]:
    validate_samples(samples)
    if set(thresholds) != set(LABELS):
        raise ValueError("THRESHOLD_LABELS_MISMATCH")
    actions: Counter[str] = Counter()
    for sample in samples:
        probabilities = sample["probabilities"]
        label = predicted_label(probabilities)
        confidence = float(probabilities[label])
        if confidence < thresholds[label]:
            action = "clarify"
        elif label == "complaint":
            action = "human_review"
        else:
            action = "auto_route"
        actions[action] += 1
    return {name: actions[name] for name in ("auto_route", "clarify", "human_review")}


def demo_samples() -> list[dict[str, object]]:
    return [
        {"id": "s1", "true_label": "refund", "probabilities": {"refund": 0.8, "complaint": 0.1, "other": 0.1}},
        {"id": "s2", "true_label": "complaint", "probabilities": {"refund": 0.2, "complaint": 0.6, "other": 0.2}},
        {"id": "s3", "true_label": "complaint", "probabilities": {"refund": 0.1, "complaint": 0.4, "other": 0.5}},
        {"id": "s4", "true_label": "other", "probabilities": {"refund": 0.1, "complaint": 0.2, "other": 0.7}},
        {"id": "s5", "true_label": "refund", "probabilities": {"refund": 0.45, "complaint": 0.1, "other": 0.45}},
    ]


def main() -> None:
    samples = demo_samples()
    thresholds = {"complaint": 0.55, "other": 0.65, "refund": 0.70}
    output = {
        "action_counts": route_actions(samples, thresholds),
        "confusion_matrix": confusion(samples),
        "cross_entropy": cross_entropy(samples),
        "metrics": classification_metrics(samples),
        "threshold_version": "thresholds-v2",
        "thresholds": thresholds,
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
