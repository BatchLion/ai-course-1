"""第15课：无需外部服务的 RAG 组件级评测示例。"""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from statistics import fmean
from typing import Optional


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    gold_ids: tuple[str, ...]
    retrieved_ids: tuple[str, ...]
    answerable: bool
    refused: bool
    claim_support: tuple[bool, ...] = ()


def _rounded(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    return float(Decimal(str(value)).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP))


def score_case(case: EvalCase, k: int) -> dict[str, object]:
    """计算一题的 Recall@K、RR、拒答正确性和声明支持率。

    RR 是单题指标。本函数刻意不把它命名为 MRR。
    """
    if k <= 0:
        raise ValueError("k must be positive")
    if len(case.retrieved_ids) != len(set(case.retrieved_ids)):
        raise ValueError("retrieved_ids must not contain duplicates")
    if case.answerable and not case.gold_ids:
        raise ValueError("answerable case must have at least one gold id")
    if not case.answerable and case.gold_ids:
        raise ValueError("unanswerable case must not contain gold ids")

    top_k = case.retrieved_ids[:k]
    if case.gold_ids:
        gold = set(case.gold_ids)
        recall = len(gold.intersection(top_k)) / len(gold)
        first_rank = next(
            (rank for rank, chunk_id in enumerate(top_k, start=1) if chunk_id in gold),
            None,
        )
        rr = 0.0 if first_rank is None else 1.0 / first_rank
    else:
        recall = None
        rr = None

    citation_support = (
        fmean(case.claim_support) if case.claim_support else None
    )
    return {
        "case_id": case.case_id,
        "citation_support_rate": _rounded(citation_support),
        "recall_at_k": _rounded(recall),
        "refusal_correct": case.refused == (not case.answerable),
        "rr": _rounded(rr),
    }


def evaluate_dataset(cases: list[EvalCase], k: int = 3) -> dict[str, object]:
    """汇总数据集指标；MRR 只对拥有 gold 的题目取 RR 均值。"""
    if not cases:
        raise ValueError("cases must not be empty")
    if len({case.case_id for case in cases}) != len(cases):
        raise ValueError("case_id must be unique")

    scores = [score_case(case, k) for case in cases]
    recalls = [score["recall_at_k"] for score in scores if score["recall_at_k"] is not None]
    rrs = [score["rr"] for score in scores if score["rr"] is not None]
    supports = [
        score["citation_support_rate"]
        for score in scores
        if score["citation_support_rate"] is not None
    ]
    return {
        "case_scores": scores,
        "citation_support_rate": _rounded(fmean(supports)) if supports else None,
        "evaluated_questions": len(cases),
        "k": k,
        "mean_recall_at_k": _rounded(fmean(recalls)) if recalls else None,
        "mrr": _rounded(fmean(rrs)) if rrs else None,
        "refusal_accuracy": _rounded(
            fmean(bool(score["refusal_correct"]) for score in scores)
        ),
    }


def build_demo() -> list[EvalCase]:
    return [
        EvalCase("q1", ("c2", "c4"), ("c9", "c2", "c4"), True, False, (True, True)),
        EvalCase("q2", ("c8",), ("c7", "c3", "c8"), True, False, (True, False)),
        EvalCase("q3", (), ("c1",), False, True),
    ]


def main() -> None:
    print(json.dumps(evaluate_dataset(build_demo()), ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
