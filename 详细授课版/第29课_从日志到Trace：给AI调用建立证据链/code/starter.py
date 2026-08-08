"""第29课起步代码：补全上下文传播、闭合事件和脱敏。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class TraceContext:
    trace_id: str
    span_id: str


def input_summary(text: str) -> dict[str, object]:
    """TODO：返回字符数和 SHA-256 前12位，禁止返回原文。"""
    raise NotImplementedError


def run_chain(*, fail_retriever: bool = False) -> dict[str, object]:
    """TODO：保证成功和异常路径都写 start/end，并传播同一 trace_id。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("请先完成 input_summary 与 run_chain；再运行 test_solution.py 对照验证。")
