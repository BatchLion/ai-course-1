"""Structured application logs, traces, and reusable episode records."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
import time
import uuid
from typing import Any, Iterator
import re


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


SENSITIVE_KEY = re.compile(r"(api[_-]?key|token|secret|password|authorization|cookie)", re.IGNORECASE)
SENSITIVE_TEXT = [
    re.compile(r"(?i)(api[_-]?key|token|secret|password)\s*[=:]\s*[^\s,;]+"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{8,}\b"),
    re.compile(r"(?<!\d)1\d{10}(?!\d)"),
]


def redact(value: Any) -> Any:
    """Recursively remove common credentials and phone-number patterns."""

    if isinstance(value, dict):
        return {
            str(key): "[REDACTED]" if SENSITIVE_KEY.search(str(key)) else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, tuple):
        return [redact(item) for item in value]
    if isinstance(value, str):
        cleaned = value
        for pattern in SENSITIVE_TEXT:
            cleaned = pattern.sub("[REDACTED]", cleaned)
        return cleaned
    return value


@dataclass(frozen=True)
class TraceContext:
    run_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    trace_id: str = field(default_factory=lambda: uuid.uuid4().hex)


class JsonlLogger:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def emit(
        self,
        event: str,
        *,
        trace: TraceContext,
        level: str = "INFO",
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        record = {
            "timestamp": utc_now(),
            "level": level,
            "event": event,
            **asdict(trace),
            "payload": redact(payload or {}),
        }
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    @contextmanager
    def span(
        self,
        name: str,
        *,
        trace: TraceContext,
        payload: dict[str, Any] | None = None,
    ) -> Iterator[dict[str, Any]]:
        started = time.perf_counter()
        state: dict[str, Any] = {"name": name, "status": "running"}
        self.emit("span.start", trace=trace, payload={"name": name, **(payload or {})})
        try:
            yield state
        except Exception as exc:
            state["status"] = "error"
            state["error_type"] = type(exc).__name__
            self.emit(
                "span.end",
                trace=trace,
                level="ERROR",
                payload={
                    "name": name,
                    "status": "error",
                    "error_type": type(exc).__name__,
                    "duration_ms": round((time.perf_counter() - started) * 1000, 2),
                },
            )
            raise
        else:
            state["status"] = "ok"
            self.emit(
                "span.end",
                trace=trace,
                payload={
                    "name": name,
                    "status": "ok",
                    "duration_ms": round((time.perf_counter() - started) * 1000, 2),
                },
            )


def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            records.append(json.loads(line))
    return records


def build_episodes(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        grouped.setdefault(str(record.get("trace_id", "unknown")), []).append(record)
    episodes = []
    for trace_id, events in grouped.items():
        errors = [event for event in events if event.get("level") == "ERROR"]
        terminated = any(
            event.get("event") in {"span.end", "run.output"}
            and event.get("payload", {}).get("status", "ok") != "error"
            for event in events
        )
        episodes.append(
            {
                "trace_id": trace_id,
                "run_id": events[0].get("run_id"),
                "event_count": len(events),
                "success": terminated and not errors,
                "events": events,
            }
        )
    return episodes
