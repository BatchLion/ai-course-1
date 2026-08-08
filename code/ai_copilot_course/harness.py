"""AI Harness: trace wrappers and episode storage conventions."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any, Callable

from .observability import JsonlLogger, TraceContext, build_episodes, read_jsonl, redact


@dataclass(frozen=True)
class RunResult:
    trace_id: str
    run_id: str
    output: Any
    success: bool


class Harness:
    def __init__(self, log_path: str | Path) -> None:
        self.logger = JsonlLogger(log_path)
        self.log_path = Path(log_path)

    def run(
        self,
        name: str,
        fn: Callable[..., Any],
        *args: Any,
        metadata: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> RunResult:
        trace = TraceContext()
        self.logger.emit("run.input", trace=trace, payload={"name": name, **(metadata or {})})
        try:
            with self.logger.span(name, trace=trace):
                output = fn(*args, **kwargs)
            self.logger.emit("run.output", trace=trace, payload={"preview": redact(repr(output)[:240]), "status": "ok"})
            return RunResult(trace.trace_id, trace.run_id, output, True)
        except Exception as exc:
            self.logger.emit(
                "run.output",
                trace=trace,
                level="ERROR",
                payload={"error": redact(str(exc)), "error_type": type(exc).__name__, "status": "error"},
            )
            return RunResult(trace.trace_id, trace.run_id, str(exc), False)

    def export_episodes(self, path: str | Path) -> list[dict[str, Any]]:
        episodes = build_episodes(read_jsonl(self.log_path))
        Path(path).write_text(
            "\n".join(json.dumps(episode, ensure_ascii=False) for episode in episodes) + "\n",
            encoding="utf-8",
        )
        return episodes

    @staticmethod
    def serialize_result(result: RunResult) -> dict[str, Any]:
        return asdict(result)
