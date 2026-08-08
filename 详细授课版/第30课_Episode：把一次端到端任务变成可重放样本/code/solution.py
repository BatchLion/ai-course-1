"""第30课：严格公开配置、完整 Episode 与可注入 Mock Replay。"""

from __future__ import annotations

import hashlib
import json
import math
import re
from copy import deepcopy
from pathlib import PurePosixPath
from typing import Any, Callable


PUBLIC_CONFIG_KEYS = {"model", "retrieval", "timeout_ms"}
VERSION_KEYS = {"code", "config_schema", "data"}
SECRET_MARKERS = ("sk-", "api_key", "password=", "token=", "bearer ")
MODEL_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
REQUIRED_EPISODE_FIELDS = {
    "artifact_refs",
    "case_id",
    "config_fingerprint",
    "expected",
    "input",
    "public_config",
    "result",
    "schema_version",
    "status",
    "task_id",
    "trace_id",
    "versions",
}


def _validate_json(value: Any, path: str = "$") -> None:
    if value is None or isinstance(value, (str, bool, int)):
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"non_finite_number:{path}")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            _validate_json(item, f"{path}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError(f"non_string_key:{path}")
            _validate_json(item, f"{path}.{key}")
        return
    raise TypeError(f"non_json_type:{path}:{type(value).__name__}")


def _contains_secret(value: Any) -> bool:
    if isinstance(value, str):
        lowered = value.casefold()
        return any(marker in lowered for marker in SECRET_MARKERS)
    if isinstance(value, list):
        return any(_contains_secret(item) for item in value)
    if isinstance(value, dict):
        return any(
            any(marker.replace("=", "") in str(key).casefold() for marker in SECRET_MARKERS)
            or _contains_secret(item)
            for key, item in value.items()
        )
    return False


def validate_public_config(config: dict[str, Any]) -> None:
    if not isinstance(config, dict):
        raise TypeError("public_config_must_be_object")
    if set(config) != PUBLIC_CONFIG_KEYS:
        unexpected = sorted(set(config) - PUBLIC_CONFIG_KEYS)
        missing = sorted(PUBLIC_CONFIG_KEYS - set(config))
        raise ValueError(f"public_config_schema:missing={missing}:unexpected={unexpected}")
    if _contains_secret(config):
        raise ValueError("public_config_contains_secret")
    if not isinstance(config["model"], str) or not MODEL_PATTERN.fullmatch(config["model"]):
        raise ValueError("public_config_invalid_model")
    timeout = config["timeout_ms"]
    if isinstance(timeout, bool) or not isinstance(timeout, int) or not 1 <= timeout <= 60_000:
        raise ValueError("public_config_invalid_timeout")
    retrieval = config["retrieval"]
    if not isinstance(retrieval, dict) or set(retrieval) != {"top_k"}:
        raise ValueError("public_config_invalid_retrieval")
    top_k = retrieval["top_k"]
    if isinstance(top_k, bool) or not isinstance(top_k, int) or not 1 <= top_k <= 100:
        raise ValueError("public_config_invalid_top_k")
    _validate_json(config)


def canonical_json(public_config: dict[str, Any]) -> str:
    validate_public_config(public_config)
    return json.dumps(public_config, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))


def config_fingerprint(public_config: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(public_config).encode("utf-8")).hexdigest()[:16]


def safe_artifact_ref(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    path = PurePosixPath(value)
    return not path.is_absolute() and ".." not in path.parts and path.parts[0] not in {"", "."}


def build_episode(
    *,
    case_id: str,
    task_id: str,
    input_data: dict[str, Any],
    expected: dict[str, Any],
    result: dict[str, Any],
    status: str,
    public_config: dict[str, Any],
    versions: dict[str, str],
    artifact_refs: list[str],
    trace_id: str,
) -> dict[str, Any]:
    if status not in {"success", "schema_error", "tool_error"}:
        raise ValueError(f"invalid_status:{status}")
    if not all(isinstance(value, str) and value for value in (case_id, task_id, trace_id)):
        raise ValueError("identity_fields_must_be_non_empty")
    validate_public_config(public_config)
    if set(versions) != VERSION_KEYS or not all(isinstance(value, str) and value for value in versions.values()):
        raise ValueError("versions_schema_error")
    if not artifact_refs or not all(safe_artifact_ref(ref) for ref in artifact_refs):
        raise ValueError("artifact_refs_must_be_safe_and_non_empty")
    for value in (input_data, expected, result):
        _validate_json(value)
    episode = {
        "artifact_refs": list(artifact_refs),
        "case_id": case_id,
        "config_fingerprint": config_fingerprint(public_config),
        "expected": deepcopy(expected),
        "input": deepcopy(input_data),
        "public_config": deepcopy(public_config),
        "result": deepcopy(result),
        "schema_version": "episode.v2",
        "status": status,
        "task_id": task_id,
        "trace_id": trace_id,
        "versions": dict(versions),
    }
    validate_episode(episode)
    return episode


def validate_episode(episode: dict[str, Any]) -> None:
    missing = sorted(REQUIRED_EPISODE_FIELDS - episode.keys())
    if missing:
        raise ValueError(f"missing_fields:{','.join(missing)}")
    if episode["schema_version"] != "episode.v2":
        raise ValueError("unsupported_schema_version")
    validate_public_config(episode["public_config"])
    if episode["config_fingerprint"] != config_fingerprint(episode["public_config"]):
        raise ValueError("config_fingerprint_mismatch")
    if set(episode["versions"]) != VERSION_KEYS:
        raise ValueError("versions_schema_error")
    if not all(safe_artifact_ref(ref) for ref in episode["artifact_refs"]):
        raise ValueError("unsafe_artifact_ref")
    _validate_json(episode)


class ReplayFailure(Exception):
    def __init__(self, status: str, result: dict[str, Any]) -> None:
        super().__init__(status)
        self.status = status
        self.result = result


Runner = Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]]


def mock_runner(input_data: dict[str, Any], public_config: dict[str, Any]) -> dict[str, Any]:
    validate_public_config(public_config)
    if input_data.get("failure_mode") == "schema_error":
        raise ReplayFailure("schema_error", {"error_type": "MissingRequiredField", "field": "citations"})
    return {"answer": "七天", "citations": ["policy.md#refund"]}


def replay_episode(episode: dict[str, Any], *, runner: Runner = mock_runner) -> dict[str, Any]:
    validate_episode(episode)
    try:
        actual_result = runner(deepcopy(episode["input"]), deepcopy(episode["public_config"]))
        actual_status = "success"
    except ReplayFailure as exc:
        actual_status, actual_result = exc.status, exc.result
    _validate_json(actual_result)
    return {
        "actual_status": actual_status,
        "case_id": episode["case_id"],
        "expected_match": actual_status == "success" and actual_result == episode["expected"],
        "provider": "mock",
        "recorded_match": actual_status == episode["status"] and actual_result == episode["result"],
        "trace_id": episode["trace_id"],
    }


def demo_config(timeout_ms: int = 800) -> dict[str, Any]:
    return {"model": "mock-v1", "retrieval": {"top_k": 4}, "timeout_ms": timeout_ms}


def demo_versions() -> dict[str, str]:
    return {"code": "commit-demo-01", "config_schema": "public-config.v1", "data": "faq-2026-08"}


def main() -> None:
    success = build_episode(
        case_id="faq-01",
        task_id="rag-answer",
        input_data={"question": "退款期限是多少？"},
        expected={"answer": "七天", "citations": ["policy.md#refund"]},
        result={"answer": "七天", "citations": ["policy.md#refund"]},
        status="success",
        public_config=demo_config(),
        versions=demo_versions(),
        artifact_refs=["traces/faq-01.jsonl"],
        trace_id="trace-episode-001",
    )
    schema_failure = build_episode(
        case_id="faq-02",
        task_id="rag-answer",
        input_data={"failure_mode": "schema_error", "question": "缺失引用时怎么办？"},
        expected={"answer": "应返回带引用的答案", "citations": ["policy.md#citations"]},
        result={"error_type": "MissingRequiredField", "field": "citations"},
        status="schema_error",
        public_config=demo_config(),
        versions=demo_versions(),
        artifact_refs=["traces/faq-02.jsonl", "errors/faq-02.json"],
        trace_id="trace-episode-002",
    )
    output = {
        "fingerprint_changes_with_timeout": config_fingerprint(demo_config()) != config_fingerprint(demo_config(1200)),
        "lesson": 30,
        "replays": [replay_episode(success), replay_episode(schema_failure)],
        "versions_and_refs_present": bool(success["versions"] and success["artifact_refs"]),
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
