"""第04课：四 span、递归脱敏且可逐行解析的确定性 JSONL。"""

from __future__ import annotations

import json


SENSITIVE = {"api_key", "authorization", "phone", "email"}
RAW_TEXT_KEYS = {"message", "prompt", "raw_prompt", "raw_response", "response_text"}
ALLOWED_STATUS = {"ok", "error"}


def safe(value):
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            normalized = key.lower()
            if normalized in SENSITIVE:
                result[key] = "***"
            elif normalized in RAW_TEXT_KEYS:
                result[key] = "[omitted]"
            else:
                result[key] = safe(item)
        return result
    if isinstance(value, list):
        return [safe(item) for item in value]
    return value


def make_event(
    timestamp: str,
    name: str,
    trace_id: str,
    span_id: str,
    parent_span_id: str | None,
    status: str,
    duration_ms: float,
    attributes: dict,
) -> dict:
    if not timestamp:
        raise ValueError("timestamp is required")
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
        "timestamp": timestamp,
        "trace_id": trace_id,
    }


def build_request_trace(schema_errors: list[str]) -> list[dict]:
    timestamp = "2026-08-08T00:00:00Z"
    trace_id = "trace-001"
    parser_status = "error" if schema_errors else "ok"
    response_status = "error" if schema_errors else "ok"
    return [
        make_event(
            timestamp,
            "request.received",
            trace_id,
            "span-request",
            None,
            "ok",
            0.0,
            {"route": "/assist", "user": {"email": "learner@example.com"}},
        ),
        make_event(
            timestamp,
            "llm.completed",
            trace_id,
            "span-llm",
            "span-request",
            "ok",
            8.5,
            {"model": "mock-v1", "prompt": "不得进入日志的原始Prompt"},
        ),
        make_event(
            timestamp,
            "parser.validate",
            trace_id,
            "span-parser",
            "span-request",
            parser_status,
            3.25,
            {
                "request": {"phone": "13800000000", "nested": [{"api_key": "sk-demo"}]},
                "schema_error_count": len(schema_errors),
            },
        ),
        make_event(
            timestamp,
            "response.sent",
            trace_id,
            "span-response",
            "span-request",
            response_status,
            0.75,
            {"http_status": 502 if schema_errors else 200, "message": "原始错误详情"},
        ),
    ]


def jsonl_lines(events: list[dict]) -> list[str]:
    return [
        json.dumps(event, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        for event in events
    ]


def main() -> None:
    events = build_request_trace(["missing evidence"])
    output = {
        "jsonl_lines": jsonl_lines(events),
        "span_count": len(events),
        "trace_id": events[0]["trace_id"],
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
