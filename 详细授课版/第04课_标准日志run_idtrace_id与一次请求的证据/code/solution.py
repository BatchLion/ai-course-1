"""第04课：确定性构造可关联、递归脱敏的 JSONL 事件。"""

from __future__ import annotations

import json


SENSITIVE = {"api_key", "authorization", "phone", "email"}
ALLOWED_STATUS = {"ok", "error"}


def safe(value):
    if isinstance(value, dict):
        return {
            key: ("***" if key.lower() in SENSITIVE else safe(item))
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [safe(item) for item in value]
    return value


def make_event(
    name: str,
    trace_id: str,
    span_id: str,
    parent_span_id: str | None,
    status: str,
    duration_ms: float,
    attributes: dict,
) -> dict:
    if not trace_id or not span_id:
        raise ValueError("trace_id and span_id are required")
    if status not in ALLOWED_STATUS:
        raise ValueError("invalid status")
    if duration_ms < 0:
        raise ValueError("duration_ms must be non-negative")
    return {
        "attributes": safe(attributes),
        "duration_ms": round(duration_ms, 2),
        "event": name,
        "parent_span_id": parent_span_id,
        "span_id": span_id,
        "status": status,
        "trace_id": trace_id,
    }


def build_validation_trace(schema_errors: list[str]) -> list[dict]:
    trace_id = "trace-001"
    root = make_event(
        "request.completed",
        trace_id,
        "span-request",
        None,
        "error" if schema_errors else "ok",
        12.5,
        {"user": {"email": "learner@example.com"}, "route": "/assist"},
    )
    parser = make_event(
        "parser.validate",
        trace_id,
        "span-parser",
        "span-request",
        "error" if schema_errors else "ok",
        3.25,
        {
            "schema_error_count": len(schema_errors),
            "request": {"phone": "13800000000", "nested": [{"api_key": "sk-demo"}]},
        },
    )
    return [root, parser]


def main() -> None:
    output = {"events": build_validation_trace(["missing evidence"])}
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
