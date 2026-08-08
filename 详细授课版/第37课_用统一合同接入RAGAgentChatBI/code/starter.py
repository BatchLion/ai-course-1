"""第37课起步代码：统一 Result、Registry 与封闭错误码。"""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable


class ErrorCode(str, Enum):
    MODULE_FAILED = "MODULE_FAILED"
    UNKNOWN_MODULE = "UNKNOWN_MODULE"
    # TODO：只增加经合同评审的稳定错误码。


@dataclass(frozen=True)
class Result:
    status: str
    data: dict[str, Any] | None
    citations: list[str]
    trace_id: str
    error_code: ErrorCode | None = None


class ModuleRegistry:
    def register(self, name: str, adapter: Callable[..., object]) -> None:
        """TODO：显式注册并拒绝静默覆盖。"""
        raise NotImplementedError

    def invoke(self, name: str, payload: dict[str, Any], *, trace_id: str) -> Result:
        """TODO：非法/自由文本错误码必须统一映射 MODULE_FAILED。"""
        raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成 Registry、Result 与错误码封闭映射后运行 test_solution.py。")
