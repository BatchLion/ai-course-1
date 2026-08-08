"""第29课：离线、确定性的 Trace 传播与脱敏示例。"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TraceContext:
    trace_id: str
    span_id: str


class TraceRecorder:
    """只接收稳定字段；原始 prompt 和异常消息不会进入事件。"""

    def __init__(self, trace_id: str = "trace-001") -> None:
        self.trace_id = trace_id
        self.events: list[dict[str, Any]] = []
        self._next_span = 1

    def new_context(self) -> TraceContext:
        span_id = f"span-{self._next_span:03d}"
        self._next_span += 1
        return TraceContext(self.trace_id, span_id)

    def start(self, ctx: TraceContext, parent: TraceContext | None, name: str) -> None:
        self.events.append(
            {
                "event": "start",
                "name": name,
                "parent_span_id": parent.span_id if parent else None,
                "span_id": ctx.span_id,
                "trace_id": ctx.trace_id,
            }
        )

    def end(
        self,
        ctx: TraceContext,
        parent: TraceContext | None,
        name: str,
        *,
        duration_ms: int,
        error: BaseException | None = None,
        artifact_ref: str | None = None,
    ) -> None:
        event: dict[str, Any] = {
            "duration_ms": duration_ms,
            "error_type": type(error).__name__ if error else None,
            "event": "end",
            "name": name,
            "parent_span_id": parent.span_id if parent else None,
            "span_id": ctx.span_id,
            "status": "error" if error else "success",
            "trace_id": ctx.trace_id,
        }
        if artifact_ref:
            event["artifact_ref"] = artifact_ref
        self.events.append(event)


def input_summary(text: str) -> dict[str, Any]:
    """记录长度与低敏摘要，不复制输入正文。"""
    return {
        "query_chars": len(text),
        "query_sha256_12": hashlib.sha256(text.encode("utf-8")).hexdigest()[:12],
    }


def run_chain(*, fail_retriever: bool = False) -> dict[str, Any]:
    secret = "sk-test-DO-NOT-LOG"
    recorder = TraceRecorder("trace-failure" if fail_retriever else "trace-success")
    root = recorder.new_context()
    recorder.start(root, None, "request")
    summary = input_summary("如何建立可验证的 AI Trace？")
    try:
        prompt = recorder.new_context()
        recorder.start(prompt, root, "prompt_builder")
        recorder.end(prompt, root, "prompt_builder", duration_ms=3)

        retriever = recorder.new_context()
        recorder.start(retriever, root, "retriever")
        if fail_retriever:
            error = TimeoutError(f"upstream timeout; api_key={secret}")
            recorder.end(
                retriever,
                root,
                "retriever",
                duration_ms=2001,
                error=error,
                artifact_ref="errors/retriever-timeout.json",
            )
            raise error
        recorder.end(retriever, root, "retriever", duration_ms=12)

        generator = recorder.new_context()
        recorder.start(generator, root, "generator")
        recorder.end(generator, root, "generator", duration_ms=41)
        recorder.end(root, None, "request", duration_ms=58)
        result = "answer_ready"
    except TimeoutError as exc:
        recorder.end(root, None, "request", duration_ms=2007, error=exc)
        result = "fallback_required"

    serialized = json.dumps(recorder.events, ensure_ascii=False, sort_keys=True)
    return {
        "events": recorder.events,
        "input_summary": summary,
        "result": result,
        "secret_absent": secret not in serialized,
    }


def main() -> None:
    success = run_chain()
    failure = run_chain(fail_retriever=True)
    output = {
        "failure": {
            "end_statuses": [
                event["status"]
                for event in failure["events"]
                if event["event"] == "end"
            ],
            "event_count": len(failure["events"]),
            "result": failure["result"],
            "secret_absent": failure["secret_absent"],
        },
        "invariants": {
            "failure_single_trace": len({e["trace_id"] for e in failure["events"]}) == 1,
            "success_single_trace": len({e["trace_id"] for e in success["events"]}) == 1,
        },
        "lesson": 29,
        "success": {
            "end_statuses": [
                event["status"]
                for event in success["events"]
                if event["event"] == "end"
            ],
            "event_count": len(success["events"]),
            "result": success["result"],
        },
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
