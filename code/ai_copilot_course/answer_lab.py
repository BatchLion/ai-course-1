"""Compare solution candidates using shared cases, quality, latency, and cost."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from statistics import mean
import time
from typing import Callable


@dataclass(frozen=True)
class Candidate:
    name: str
    answer_fn: Callable[[str], str]
    estimated_cost_per_call: float


@dataclass(frozen=True)
class CandidateScore:
    name: str
    quality: float
    latency_ms: float
    estimated_cost: float
    failures: list[str]
    decision_score: float


def keyword_quality(answer: str, expected_terms: list[str]) -> float:
    if not expected_terms:
        return 1.0
    return sum(term.lower() in answer.lower() for term in expected_terms) / len(expected_terms)


def compare_candidates(
    candidates: list[Candidate],
    cases: list[tuple[str, list[str]]],
    *,
    quality_weight: float = 0.75,
    cost_weight: float = 0.25,
    minimum_quality: float = 0.6,
) -> dict[str, object]:
    if not 0 <= minimum_quality <= 1:
        raise ValueError("minimum_quality must be between 0 and 1")
    scores: list[CandidateScore] = []
    max_cost = max((candidate.estimated_cost_per_call for candidate in candidates), default=1.0) or 1.0
    for candidate in candidates:
        qualities: list[float] = []
        latencies: list[float] = []
        failures: list[str] = []
        for question, expected_terms in cases:
            started = time.perf_counter()
            try:
                answer = candidate.answer_fn(question)
            except Exception as exc:
                answer = ""
                failures.append(f"{question}: {type(exc).__name__}")
            latencies.append((time.perf_counter() - started) * 1000)
            qualities.append(keyword_quality(answer, expected_terms))
        quality = mean(qualities) if qualities else 0.0
        latency = mean(latencies) if latencies else 0.0
        normalized_cost = candidate.estimated_cost_per_call / max_cost
        decision = quality_weight * quality + cost_weight * (1 - normalized_cost)
        scores.append(
            CandidateScore(
                candidate.name,
                round(quality, 4),
                round(latency, 3),
                candidate.estimated_cost_per_call,
                failures,
                round(decision, 4),
            )
        )
    eligible = [score for score in scores if score.quality >= minimum_quality]
    ranked = sorted(eligible, key=lambda score: score.decision_score, reverse=True)
    return {
        "ranking": [asdict(score) for score in sorted(scores, key=lambda score: score.decision_score, reverse=True)],
        "eligible": [score.name for score in ranked],
        "recommended": ranked[0].name if ranked else None,
        "decision_note": (
            "质量门槛优先；成本只在质量达标的方案间用于决策。"
            if ranked
            else "没有方案达到质量门槛，不建议发布。"
        ),
    }
