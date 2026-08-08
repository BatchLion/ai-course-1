"""第13课：严格回答Schema、引用闭包与可对账拒答Trace。"""

from __future__ import annotations

import json
import math


REFUSAL_REASONS = {"no_evidence", "low_score", "conflicting_evidence"}
ANSWER_FIELDS = {"answer", "answerability", "citation_ids", "refusal_reason"}


def validate_retrieved(retrieved: list[dict]) -> None:
    if not isinstance(retrieved, list):
        raise ValueError("retrieved must be a list")
    seen = set()
    for item in retrieved:
        if not isinstance(item, dict):
            raise ValueError("retrieved item must be an object")
        citation_id = item.get("citation_id")
        if not isinstance(citation_id, str) or not citation_id:
            raise ValueError("citation_id must be a non-empty string")
        if citation_id in seen:
            raise ValueError("citation_id must be unique")
        seen.add(citation_id)
        score = item.get("score")
        if (
            isinstance(score, bool)
            or not isinstance(score, (int, float))
            or not math.isfinite(score)
            or not 0.0 <= score <= 1.0
        ):
            raise ValueError("score must be finite and between 0 and 1")
        if not isinstance(item.get("facts", {}), dict):
            raise ValueError("facts must be an object")


def validate_answer(answer: dict, retrieved: list[dict]) -> dict:
    if not isinstance(answer, dict) or set(answer) != ANSWER_FIELDS:
        raise ValueError("answer must contain exactly the schema fields")
    if not isinstance(answer["answer"], str):
        raise ValueError("answer must be a string")
    if type(answer["answerability"]) is not bool:
        raise ValueError("answerability must be a boolean")
    if (
        not isinstance(answer["citation_ids"], list)
        or not all(isinstance(item, str) and item for item in answer["citation_ids"])
    ):
        raise ValueError("citation_ids must be a list of non-empty strings")
    if answer["refusal_reason"] is not None and not isinstance(answer["refusal_reason"], str):
        raise ValueError("refusal_reason must be a string or null")
    validate_retrieved(retrieved)
    allowed = {item["citation_id"] for item in retrieved}
    cited = set(answer["citation_ids"])
    unknown = cited - allowed
    if unknown:
        raise ValueError(f"unknown citations: {sorted(unknown)}")
    if answer["answerability"]:
        if not answer["answer"].strip():
            raise ValueError("answerable result needs answer")
        if not cited:
            raise ValueError("answerable result needs citations")
        if answer["refusal_reason"] is not None:
            raise ValueError("answerable result cannot have refusal_reason")
    else:
        if answer["answer"].strip():
            raise ValueError("refusal must not contain factual answer")
        if answer["citation_ids"]:
            raise ValueError("refusal must not contain citations")
        if answer["refusal_reason"] not in REFUSAL_REASONS:
            raise ValueError("valid refusal_reason required")
    return answer


def evidence_problem(retrieved: list[dict], threshold: float) -> str | None:
    if not 0.0 <= threshold <= 1.0:
        raise ValueError("threshold must be between 0 and 1")
    if not retrieved:
        return "no_evidence"
    validate_retrieved(retrieved)
    if max(item["score"] for item in retrieved) < threshold:
        return "low_score"
    values_by_key: dict[str, set[str]] = {}
    for item in retrieved:
        for key, value in item["facts"].items():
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
        result = validate_answer(
            {
                "answer": "",
                "answerability": False,
                "citation_ids": [],
                "refusal_reason": problem,
            },
            retrieved,
        )
        decision = "refuse"
    else:
        result = validate_answer(generator.generate(retrieved), retrieved)
        decision = "generate"
    return {
        "result": result,
        "trace": {
            "decision": decision,
            "refusal_reason": result["refusal_reason"],
            "retrieved_count": len(retrieved),
        },
    }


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
