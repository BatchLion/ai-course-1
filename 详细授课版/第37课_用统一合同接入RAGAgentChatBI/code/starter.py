"""第37课起步代码：实现统一 Result、显式 Registry 与故障隔离。"""

from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class Result:
    module: str
    status: str
    data: dict[str, Any] | None
    citations: list[str]
    trace_id: str
    error_code: str | None = None


class ModuleRegistry:
    def register(self, name: str, adapter: Callable[..., object]) -> None:
        """TODO：显式注册并拒绝静默覆盖。"""
        raise NotImplementedError

    def invoke(self, name: str, payload: dict[str, Any], *, trace_id: str) -> Result:
        """TODO：统一成功/错误合同，隐藏底层异常消息。"""
        raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成 Registry 与 Result 合同后运行 test_solution.py。")
