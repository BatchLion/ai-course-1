"""Reusable component-level evaluation metrics and dataset runner."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from statistics import mean
from typing import Callable


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    question: str
    expected_terms: list[str]
    expected_source: str | None = None
    should_refuse: bool = False


@dataclass(frozen=True)
class EvalResult:
    case_id: str
    term_recall: float
    citation_hit: float
    refusal_correct: float
    score: float
    answer: str


def term_recall(answer: str, expected_terms: list[str]) -> float:
    if not expected_terms:
        return 1.0
    return sum(term.lower() in answer.lower() for term in expected_terms) / len(expected_terms)


def evaluate_case(
    case: EvalCase,
    answer: str,
    sources: list[str],
    refused: bool,
) -> EvalResult:
    if case.should_refuse:
        refusal = float(refused)
        return EvalResult(case.case_id, 0.0, 0.0, refusal, refusal, answer)
    recall = term_recall(answer, case.expected_terms) if not refused else 0.0
    citation = (
        1.0
        if case.expected_source is None
        else float(case.expected_source in sources)
    )
    refusal = float(not refused)
    score = 0.5 * recall + 0.25 * citation + 0.25 * refusal
    return EvalResult(case.case_id, recall, citation, refusal, score, answer)


def run_evaluation(
    cases: list[EvalCase],
    answer_fn: Callable[[str], tuple[str, list[str], bool]],
) -> dict[str, object]:
    results: list[EvalResult] = []
    for case in cases:
        answer, sources, refused = answer_fn(case.question)
        results.append(evaluate_case(case, answer, sources, refused))
    return {
        "summary": {
            "cases": len(results),
            "average_score": round(mean(result.score for result in results), 4) if results else 0,
            "refusal_accuracy": round(mean(result.refusal_correct for result in results), 4)
            if results
            else 0,
        },
        "results": [asdict(result) for result in results],
    }


def load_cases(path: str | Path) -> list[EvalCase]:
    text = Path(path).read_text(encoding="utf-8").strip()
    if not text:
        return []
    if text.startswith("["):
        payload = json.loads(text)
    else:
        payload = [json.loads(line) for line in text.splitlines() if line.strip()]
    return [EvalCase(**item) for item in payload]


def recall_at_k(retrieved_ids: list[str], relevant_ids: list[str], k: int) -> float:
    if not relevant_ids:
        return 1.0
    return len(set(retrieved_ids[:k]) & set(relevant_ids)) / len(set(relevant_ids))


def reciprocal_rank(retrieved_ids: list[str], relevant_ids: list[str]) -> float:
    relevant = set(relevant_ids)
    for index, item in enumerate(retrieved_ids, 1):
        if item in relevant:
            return 1.0 / index
    return 0.0


def citation_support_rate(cited_ids: list[str], supported_ids: list[str]) -> float:
    if not cited_ids:
        return 1.0 if not supported_ids else 0.0
    return len(set(cited_ids) & set(supported_ids)) / len(set(cited_ids))
