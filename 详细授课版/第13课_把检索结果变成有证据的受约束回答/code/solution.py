"""第13课：引用闭包、生成前拒答和一致的 RAG 状态。"""

from __future__ import annotations

import json


REFUSAL_REASONS = {"no_evidence", "low_score", "conflicting_evidence"}


def validate_answer(answer: dict, retrieved: list[dict]) -> dict:
    allowed = {item["citation_id"] for item in retrieved}
    cited = set(answer.get("citation_ids", []))
    unknown = cited - allowed
    if unknown:
        raise ValueError(f"unknown citations: {sorted(unknown)}")
    if answer.get("answerability") is True:
        if not answer.get("answer", "").strip():
            raise ValueError("answerable result needs answer")
        if not cited:
            raise ValueError("answerable result needs citations")
        if answer.get("refusal_reason") is not None:
            raise ValueError("answerable result cannot have refusal_reason")
    else:
        if answer.get("answer", "").strip():
            raise ValueError("refusal must not contain factual answer")
        if answer.get("citation_ids"):
            raise ValueError("refusal must not contain citations")
        if answer.get("refusal_reason") not in REFUSAL_REASONS:
            raise ValueError("valid refusal_reason required")
    return answer


def evidence_problem(retrieved: list[dict], threshold: float) -> str | None:
    if not 0.0 <= threshold <= 1.0:
        raise ValueError("threshold must be between 0 and 1")
    if not retrieved:
        return "no_evidence"
    if max(item["score"] for item in retrieved) < threshold:
        return "low_score"
    values_by_key: dict[str, set[str]] = {}
    for item in retrieved:
        for key, value in item.get("facts", {}).items():
            values_by_key.setdefault(key, set()).add(str(value))
    if any(len(values) > 1 for values in values_by_key.values()):
        return "conflicting_evidence"
    return None


class MockGenerator:
    def __init__(self) -> None:
        self.call_count = 0

    def generate(self, retrieved: list[dict]) -> dict:
        self.call_count += 1
        first = retrieved[0]
        return {
            "answer": first["facts"]["refund_rule"],
            "answerability": True,
            "citation_ids": [first["citation_id"]],
            "refusal_reason": None,
        }


def run_rag(retrieved: list[dict], generator: MockGenerator, threshold: float = 0.6) -> dict:
    problem = evidence_problem(retrieved, threshold)
    if problem:
        return validate_answer(
            {
                "answer": "",
                "answerability": False,
                "citation_ids": [],
                "refusal_reason": problem,
            },
            retrieved,
        )
    return validate_answer(generator.generate(retrieved), retrieved)


def main() -> None:
    generator = MockGenerator()
    answerable = [
        {"citation_id": "c1", "facts": {"refund_rule": "请提供订单号。"}, "score": 0.91}
    ]
    low = [{"citation_id": "c2", "facts": {"refund_rule": "低分内容"}, "score": 0.2}]
    conflict = [
        {"citation_id": "c3", "facts": {"refund_days": 2}, "score": 0.9},
        {"citation_id": "c4", "facts": {"refund_days": 5}, "score": 0.88},
    ]
    output = {
        "answerable": run_rag(answerable, generator),
        "generator_calls": generator.call_count,
        "refusals": [
            run_rag([], generator),
            run_rag(low, generator),
            run_rag(conflict, generator),
        ],
    }
    output["generator_calls"] = generator.call_count
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
