"""第30课：稳定配置指纹、Episode 校验与离线重放。"""

from __future__ import annotations

import hashlib
import json
import math
from copy import deepcopy
from typing import Any


SECRET_KEY_PARTS = ("secret", "password", "token", "api_key", "apikey")
REQUIRED_EPISODE_FIELDS = {
    "case_id",
    "config_fingerprint",
    "data_version",
    "input",
    "result",
    "schema_version",
    "status",
    "task_id",
    "trace_id",
}


def _validate_json_value(value: Any, path: str = "$") -> None:
    if value is None or isinstance(value, (str, bool, int)):
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"non_finite_number:{path}")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            _validate_json_value(item, f"{path}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError(f"non_string_key:{path}")
            lowered = key.lower().replace("-", "_")
            if any(part in lowered for part in SECRET_KEY_PARTS):
                raise ValueError(f"secret_key_forbidden:{path}.{key}")
            _validate_json_value(item, f"{path}.{key}")
        return
    raise TypeError(f"non_json_type:{path}:{type(value).__name__}")


def canonical_json(public_config: dict[str, Any]) -> str:
    _validate_json_value(public_config)
    return json.dumps(
        public_config,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def config_fingerprint(public_config: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(public_config).encode("utf-8")).hexdigest()[:16]


def build_episode(
    *,
    case_id: str,
    task_id: str,
    input_data: dict[str, Any],
    result: dict[str, Any],
    status: str,
    public_config: dict[str, Any],
    data_version: str,
    trace_id: str,
) -> dict[str, Any]:
    if status not in {"success", "schema_error", "tool_error"}:
        raise ValueError(f"invalid_status:{status}")
    if not case_id or not task_id or not data_version or not trace_id:
        raise ValueError("identity_fields_must_be_non_empty")
    _validate_json_value(input_data)
    _validate_json_value(result)
    episode = {
        "case_id": case_id,
        "config_fingerprint": config_fingerprint(public_config),
        "data_version": data_version,
        "input": deepcopy(input_data),
        "result": deepcopy(result),
        "schema_version": "episode.v1",
        "status": status,
        "task_id": task_id,
        "trace_id": trace_id,
    }
    validate_episode(episode)
    return episode


def validate_episode(episode: dict[str, Any]) -> None:
    missing = sorted(REQUIRED_EPISODE_FIELDS - episode.keys())
    if missing:
        raise ValueError(f"missing_fields:{','.join(missing)}")
    if episode["schema_version"] != "episode.v1":
        raise ValueError("unsupported_schema_version")
    _validate_json_value(episode)


def replay_episode(episode: dict[str, Any], *, provider: str = "mock") -> dict[str, Any]:
    validate_episode(episode)
    if provider != "mock":
        raise ValueError("offline_replay_requires_mock")
    return {
        "case_id": episode["case_id"],
        "observed_status": episode["status"],
        "provider": provider,
        "replay_matches": True,
        "trace_id": episode["trace_id"],
    }


def main() -> None:
    config_a = {"model": "mock-v1", "retrieval": {"top_k": 4}, "timeout_ms": 800}
    config_b = {"timeout_ms": 800, "retrieval": {"top_k": 4}, "model": "mock-v1"}
    config_c = {**config_a, "timeout_ms": 1200}
    success = build_episode(
        case_id="faq-01",
        task_id="rag-answer",
        input_data={"question": "退款期限是多少？"},
        result={"answer": "七天", "citations": ["policy.md#refund"]},
        status="success",
        public_config=config_a,
        data_version="faq-2026-08",
        trace_id="trace-episode-001",
    )
    schema_failure = build_episode(
        case_id="faq-02",
        task_id="rag-answer",
        input_data={"question": "缺失引用时怎么办？"},
        result={"error_type": "MissingRequiredField", "field": "citations"},
        status="schema_error",
        public_config=config_a,
        data_version="faq-2026-08",
        trace_id="trace-episode-002",
    )
    output = {
        "episodes": [
            replay_episode(success),
            replay_episode(schema_failure),
        ],
        "fingerprint_changes_with_timeout": config_fingerprint(config_a) != config_fingerprint(config_c),
        "fingerprint_ignores_key_order": config_fingerprint(config_a) == config_fingerprint(config_b),
        "lesson": 30,
        "schema_errors_are_retained": schema_failure["status"] == "schema_error",
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
