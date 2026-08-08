"""第29课：用 contextmanager 保证 Span 闭合并隔离遥测写入故障。"""

from __future__ import annotations

import hashlib
import json
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, Callable, Iterator


@dataclass(frozen=True)
class TraceContext:
    trace_id: str
    span_id: str


Writer = Callable[[dict[str, Any]], None]


class TraceRecorder:
    def __init__(self, trace_id: str, writer: Writer | None = None) -> None:
        self.trace_id = trace_id
        self.events: list[dict[str, Any]] = []
        self.diagnostics: list[str] = []
        self._next_span = 1
        self._writer = writer or self.events.append

    def new_context(self) -> TraceContext:
        context = TraceContext(self.trace_id, f"span-{self._next_span:03d}")
        self._next_span += 1
        return context

    def emit(self, event: dict[str, Any]) -> None:
        """遥测是旁路：写入失败只留下低敏诊断，不覆盖业务结果或异常。"""
        try:
            self._writer(event)
        except Exception as exc:
            self.diagnostics.append(f"telemetry_write_failed:{type(exc).__name__}")


@contextmanager
def span(
    recorder: TraceRecorder,
    parent: TraceContext | None,
    name: str,
    *,
    duration_ms: int,
    artifact_ref: str | None = None,
) -> Iterator[TraceContext]:
    context = recorder.new_context()
    base = {
        "name": name,
        "parent_span_id": parent.span_id if parent else None,
        "span_id": context.span_id,
        "trace_id": context.trace_id,
    }
    recorder.emit({"event": "start", **base})
    error: BaseException | None = None
    try:
        yield context
    except BaseException as exc:
        error = exc
        raise
    finally:
        end_event: dict[str, Any] = {
            "duration_ms": duration_ms,
            "error_type": type(error).__name__ if error else None,
            "event": "end",
            "status": "error" if error else "success",
            **base,
        }
        if artifact_ref and error:
            end_event["artifact_ref"] = artifact_ref
        recorder.emit(end_event)


def input_summary(text: str) -> dict[str, Any]:
    return {
        "query_chars": len(text),
        "query_sha256_12": hashlib.sha256(text.encode("utf-8")).hexdigest()[:12],
    }


def run_chain(
    *,
    fail_component: str | None = None,
    writer: Writer | None = None,
) -> dict[str, Any]:
    if fail_component not in {None, "prompt_builder", "retriever", "generator"}:
        raise ValueError("unknown_failure_component")
    secret = "sk-test-DO-NOT-LOG"
    recorder = TraceRecorder(
        "trace-failure" if fail_component else "trace-success",
        writer=writer,
    )
    result = "answer_ready"
    try:
        with span(recorder, None, "request", duration_ms=2007 if fail_component else 58) as root:
            with span(recorder, root, "prompt_builder", duration_ms=3):
                if fail_component == "prompt_builder":
                    raise RuntimeError("prompt build failed")
            with span(
                recorder,
                root,
                "retriever",
                duration_ms=2001 if fail_component == "retriever" else 12,
                artifact_ref="errors/retriever-timeout.json",
            ):
                if fail_component == "retriever":
                    raise TimeoutError(f"upstream timeout; api_key={secret}")
            with span(recorder, root, "generator", duration_ms=41):
                if fail_component == "generator":
                    raise RuntimeError("generator failed")
    except Exception:
        result = "fallback_required"

    serialized = json.dumps(recorder.events, ensure_ascii=False, sort_keys=True)
    return {
        "diagnostics": recorder.diagnostics,
        "events": recorder.events,
        "input_summary": input_summary("如何建立可验证的 AI Trace？"),
        "result": result,
        "secret_absent": secret not in serialized,
    }


class FailingWriter:
    def __call__(self, event: dict[str, Any]) -> None:
        raise OSError("telemetry backend unavailable")


def spans_are_closed(events: list[dict[str, Any]]) -> bool:
    starts = {event["span_id"] for event in events if event["event"] == "start"}
    ends = {event["span_id"] for event in events if event["event"] == "end"}
    return starts == ends


def main() -> None:
    success = run_chain()
    timeout = run_chain(fail_component="retriever")
    unexpected = run_chain(fail_component="generator")
    writer_failure = run_chain(writer=FailingWriter())
    output = {
        "lesson": 29,
        "success": {
            "closed": spans_are_closed(success["events"]),
            "event_count": len(success["events"]),
            "result": success["result"],
        },
        "timeout": {
            "closed": spans_are_closed(timeout["events"]),
            "error_spans": [
                event["name"]
                for event in timeout["events"]
                if event["event"] == "end" and event["status"] == "error"
            ],
            "result": timeout["result"],
            "secret_absent": timeout["secret_absent"],
        },
        "unexpected_exception_closed": spans_are_closed(unexpected["events"]),
        "writer_failure": {
            "business_result": writer_failure["result"],
            "diagnostic_count": len(writer_failure["diagnostics"]),
            "written_event_count": len(writer_failure["events"]),
        },
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
