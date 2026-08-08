"""第32课：硬门、完整性检查与四目标 Pareto 前沿。"""

from __future__ import annotations

import json
import math
from typing import Any


METRIC_DIRECTIONS = {
    "quality": "max",
    "cost": "min",
    "latency": "min",
    "risk": "min",
}


def validate_candidate(name: str, candidate: dict[str, Any]) -> tuple[bool, str]:
    if candidate.get("gates_passed") is not True:
        return False, "blocked"
    metrics = candidate.get("metrics")
    if not isinstance(metrics, dict):
        return False, "incomplete"
    missing = sorted(set(METRIC_DIRECTIONS) - metrics.keys())
    if missing:
        return False, f"incomplete:{','.join(missing)}"
    for key in METRIC_DIRECTIONS:
        value = metrics[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            return False, f"invalid_metric:{key}"
        if key in {"cost", "latency", "risk"} and value < 0:
            return False, f"invalid_metric:{key}"
    return True, "eligible"


def dominates(left: dict[str, float], right: dict[str, float]) -> bool:
    no_worse = []
    strictly_better = []
    for metric, direction in METRIC_DIRECTIONS.items():
        if direction == "max":
            no_worse.append(left[metric] >= right[metric])
            strictly_better.append(left[metric] > right[metric])
        else:
            no_worse.append(left[metric] <= right[metric])
            strictly_better.append(left[metric] < right[metric])
    return all(no_worse) and any(strictly_better)


def pareto_analysis(candidates: dict[str, dict[str, Any]]) -> dict[str, Any]:
    statuses: dict[str, str] = {}
    eligible: dict[str, dict[str, float]] = {}
    for name, candidate in candidates.items():
        ok, reason = validate_candidate(name, candidate)
        statuses[name] = reason
        if ok:
            eligible[name] = candidate["metrics"]
    front = []
    for name, metrics in eligible.items():
        if not any(
            dominates(other_metrics, metrics)
            for other_name, other_metrics in eligible.items()
            if other_name != name
        ):
            front.append(name)
        else:
            statuses[name] = "dominated"
    return {"pareto": sorted(front), "statuses": dict(sorted(statuses.items()))}


def choose_reversible_defaults(
    candidates: dict[str, dict[str, Any]], pareto_names: list[str]
) -> dict[str, str]:
    if len(pareto_names) < 2:
        raise ValueError("need_at_least_two_pareto_options")
    default = min(
        pareto_names,
        key=lambda name: (
            candidates[name]["metrics"]["risk"],
            -candidates[name]["metrics"]["quality"],
            name,
        ),
    )
    fallback_options = [name for name in pareto_names if name != default]
    fallback = min(
        fallback_options,
        key=lambda name: (
            candidates[name]["metrics"]["cost"],
            candidates[name]["metrics"]["latency"],
            name,
        ),
    )
    return {"default": default, "fallback": fallback}


def demo_candidates() -> dict[str, dict[str, Any]]:
    return {
        "balanced": {
            "gates_passed": True,
            "metrics": {"quality": 0.88, "cost": 1.0, "latency": 500, "risk": 0.08},
        },
        "budget": {
            "gates_passed": True,
            "metrics": {"quality": 0.80, "cost": 0.5, "latency": 450, "risk": 0.12},
        },
        "dominated": {
            "gates_passed": True,
            "metrics": {"quality": 0.75, "cost": 2.5, "latency": 1200, "risk": 0.20},
        },
        "high_quality": {
            "gates_passed": True,
            "metrics": {"quality": 0.92, "cost": 2.0, "latency": 900, "risk": 0.10},
        },
        "missing_risk": {
            "gates_passed": True,
            "metrics": {"quality": 0.91, "cost": 0.8, "latency": 400},
        },
        "unsafe": {
            "gates_passed": False,
            "metrics": {"quality": 0.95, "cost": 0.8, "latency": 400, "risk": 0.40},
        },
    }


def main() -> None:
    candidates = demo_candidates()
    analysis = pareto_analysis(candidates)
    output = {
        "decision": choose_reversible_defaults(candidates, analysis["pareto"]),
        "lesson": 32,
        "pareto": analysis["pareto"],
        "statuses": analysis["statuses"],
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
