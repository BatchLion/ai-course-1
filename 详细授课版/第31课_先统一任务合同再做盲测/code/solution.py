"""第31课：字段白名单盲包与隔离的私有解盲映射。"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any


REQUIRED_RECORD_FIELDS = {"answer", "citations", "status", "trace_id"}
PUBLIC_FIELDS = {
    "answer",
    "candidate_id",
    "case_id",
    "citations",
    "error_code",
    "position",
    "status",
    "trace_ref",
}
CASE_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def validate_candidate_record(name: str, record: dict[str, Any]) -> None:
    missing = sorted(REQUIRED_RECORD_FIELDS - record.keys())
    if missing:
        raise ValueError(f"candidate_contract_error:{name}:missing:{','.join(missing)}")
    if record["status"] not in {"success", "error"}:
        raise ValueError(f"candidate_contract_error:{name}:invalid_status")
    if not isinstance(record["citations"], list) or not all(isinstance(item, str) for item in record["citations"]):
        raise TypeError(f"candidate_contract_error:{name}:citations_not_string_list")
    answer = record["answer"]
    if record["status"] == "success" and (not isinstance(answer, str) or not answer):
        raise ValueError(f"candidate_contract_error:{name}:success_requires_answer")
    if record["status"] == "error":
        if answer is not None or not isinstance(record.get("error_code"), str):
            raise ValueError(f"candidate_contract_error:{name}:error_contract")
    if isinstance(answer, str) and name.casefold() in answer.casefold():
        raise ValueError(f"identity_leak:{name}:answer")
    if not isinstance(record["trace_id"], str) or not record["trace_id"]:
        raise ValueError(f"candidate_contract_error:{name}:trace_id")


def _candidate_order(case_id: str, names: list[str], seed: int) -> list[str]:
    return sorted(
        names,
        key=lambda name: hashlib.sha256(f"{seed}:{case_id}:{name}".encode("utf-8")).hexdigest(),
    )


def build_blind_pack(
    case_id: str,
    candidates: dict[str, dict[str, Any]],
    *,
    seed: int,
) -> tuple[list[dict[str, Any]], dict[str, dict[str, str]]]:
    if not CASE_PATTERN.fullmatch(case_id):
        raise ValueError("invalid_case_id")
    if len(candidates) < 2:
        raise ValueError("blind_test_requires_at_least_two_candidates")
    for name, record in candidates.items():
        validate_candidate_record(name, record)
    public_records: list[dict[str, Any]] = []
    private_mapping: dict[str, dict[str, str]] = {}
    for position, name in enumerate(_candidate_order(case_id, list(candidates), seed)):
        alias = f"candidate-{chr(ord('A') + position)}"
        record = candidates[name]
        trace_ref = f"trace-ref-{case_id}-{position + 1:02d}"
        private_mapping[alias] = {
            "candidate_name": name,
            "trace_id": record["trace_id"],
            "trace_ref": trace_ref,
        }
        public_records.append(
            {
                "answer": record["answer"],
                "candidate_id": alias,
                "case_id": case_id,
                "citations": list(record["citations"]),
                "error_code": record.get("error_code"),
                "position": position,
                "status": record["status"],
                "trace_ref": trace_ref,
            }
        )
    return public_records, private_mapping


def public_pack_is_blind(
    records: list[dict[str, Any]],
    *,
    candidate_names: list[str],
    identity_markers: list[str] | None = None,
) -> bool:
    if any(set(record) != PUBLIC_FIELDS for record in records):
        return False
    payload = json.dumps(records, ensure_ascii=False, sort_keys=True).casefold()
    forbidden = [*candidate_names, *(identity_markers or [])]
    return all(marker and marker.casefold() not in payload for marker in forbidden)


def mapping_fingerprint(mapping: dict[str, dict[str, str]]) -> str:
    raw = json.dumps(mapping, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def main() -> None:
    candidates = {
        "baseline": {
            "answer": "退款申请应在签收后七天内提交。",
            "citations": ["policy.md#refund"],
            "model_id": "Vendor Baseline 1",
            "status": "success",
            "trace_id": "trace-base-01",
        },
        "rag_v2": {
            "answer": "签收后七天内可申请退款。",
            "citations": ["policy.md#refund"],
            "model_id": "Vendor RAG 2",
            "status": "success",
            "trace_id": "trace-rag-01",
        },
        "slow_model": {
            "answer": None,
            "citations": [],
            "error_code": "TIMEOUT",
            "model_id": "Vendor Slow 3",
            "status": "error",
            "trace_id": "trace-slow-01",
        },
    }
    records, private_map = build_blind_pack("refund-01", candidates, seed=202608)
    repeated, repeated_map = build_blind_pack("refund-01", candidates, seed=202608)
    serialized_public = json.dumps(records, ensure_ascii=False, sort_keys=True)
    output = {
        "all_candidates_retained": len(records) == len(candidates),
        "lesson": 31,
        "mapping_reproducible": records == repeated and private_map == repeated_map,
        "private_mapping_fingerprint_length": len(mapping_fingerprint(private_map)),
        "private_trace_ids_excluded": all(record["trace_id"] not in serialized_public for record in candidates.values()),
        "public_fields": sorted(PUBLIC_FIELDS),
        "public_pack_is_blind": public_pack_is_blind(
            records,
            candidate_names=list(candidates),
            identity_markers=[record["model_id"] for record in candidates.values()],
        ),
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
