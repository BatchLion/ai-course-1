"""第31课：共同任务合同与不泄露候选身份的确定性盲评包。"""

from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from typing import Any


REQUIRED_RECORD_FIELDS = {"answer", "citations", "status", "trace_id"}


def validate_candidate_record(name: str, record: dict[str, Any]) -> None:
    missing = sorted(REQUIRED_RECORD_FIELDS - record.keys())
    if missing:
        raise ValueError(f"candidate_contract_error:{name}:missing:{','.join(missing)}")
    if record["status"] not in {"success", "error"}:
        raise ValueError(f"candidate_contract_error:{name}:invalid_status")
    if not isinstance(record["citations"], list):
        raise TypeError(f"candidate_contract_error:{name}:citations_not_list")
    answer = record["answer"]
    if answer is not None and not isinstance(answer, str):
        raise TypeError(f"candidate_contract_error:{name}:answer_not_string")
    if answer and name.casefold() in answer.casefold():
        raise ValueError(f"identity_leak:{name}:answer")


def _candidate_order(case_id: str, names: list[str], seed: int) -> list[str]:
    return sorted(
        names,
        key=lambda name: hashlib.sha256(
            f"{seed}:{case_id}:{name}".encode("utf-8")
        ).hexdigest(),
    )


def build_blind_pack(
    case_id: str,
    candidates: dict[str, dict[str, Any]],
    *,
    seed: int,
) -> tuple[list[dict[str, Any]], dict[str, str]]:
    if len(candidates) < 2:
        raise ValueError("blind_test_requires_at_least_two_candidates")
    for name, record in candidates.items():
        validate_candidate_record(name, record)
    ordered = _candidate_order(case_id, list(candidates), seed)
    mapping: dict[str, str] = {}
    public_records: list[dict[str, Any]] = []
    for index, name in enumerate(ordered):
        alias = f"candidate-{chr(ord('A') + index)}"
        mapping[alias] = name
        record = deepcopy(candidates[name])
        record.update({"candidate_id": alias, "case_id": case_id})
        public_records.append(record)
    return public_records, mapping


def public_pack_is_blind(records: list[dict[str, Any]], candidate_names: list[str]) -> bool:
    payload = json.dumps(records, ensure_ascii=False, sort_keys=True).casefold()
    return all(name.casefold() not in payload for name in candidate_names)


def blind_map_fingerprint(mapping: dict[str, str]) -> str:
    canonical = json.dumps(mapping, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:12]


def main() -> None:
    candidates = {
        "baseline": {
            "answer": "退款申请应在签收后七天内提交。",
            "citations": ["policy.md#refund"],
            "status": "success",
            "trace_id": "trace-base-01",
        },
        "rag_v2": {
            "answer": "签收后七天内可申请退款。",
            "citations": ["policy.md#refund"],
            "status": "success",
            "trace_id": "trace-rag-01",
        },
        "slow_model": {
            "answer": None,
            "citations": [],
            "status": "error",
            "trace_id": "trace-slow-01",
        },
    }
    records, mapping = build_blind_pack("refund-01", candidates, seed=202608)
    repeated, repeated_mapping = build_blind_pack("refund-01", candidates, seed=202608)
    output = {
        "all_candidates_retained": len(records) == len(candidates),
        "blind_map_fingerprint": blind_map_fingerprint(mapping),
        "error_records": sum(record["status"] == "error" for record in records),
        "lesson": 31,
        "mapping_reproducible": mapping == repeated_mapping and records == repeated,
        "public_aliases": sorted(record["candidate_id"] for record in records),
        "public_pack_is_blind": public_pack_is_blind(records, list(candidates)),
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
