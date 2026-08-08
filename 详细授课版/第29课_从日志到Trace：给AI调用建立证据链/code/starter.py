"""第29课起步代码：补全 Span 上下文管理器和旁路遥测。"""

from contextlib import contextmanager
from dataclasses import dataclass
from typing import Iterator


@dataclass(frozen=True)
class TraceContext:
    trace_id: str
    span_id: str


def safe_emit(writer, event: dict[str, object], diagnostics: list[str]) -> None:
    """TODO：writer 失败只写低敏诊断，不抛出并覆盖业务控制流。"""
    raise NotImplementedError


@contextmanager
def span(writer, parent: TraceContext | None, name: str) -> Iterator[TraceContext]:
    """TODO：start/end 使用同一 Span；except 继续抛出；finally 必须闭合。"""
    raise NotImplementedError
    yield TraceContext("trace-todo", "span-todo")


if __name__ == "__main__":
    raise SystemExit("完成 safe_emit 与 span 后运行 test_solution.py。")
