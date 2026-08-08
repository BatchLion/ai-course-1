"""第38课起步代码：实现 fail-closed 发布门与 RC manifest。"""

from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class GateResult:
    name: str
    status: str


def package_release(version: str, files: dict[str, bytes]) -> dict[str, Any]:
    """TODO：只接受 rc1，输出每个文件的大小和 SHA-256 manifest。"""
    raise NotImplementedError


def run_release(gates: list[GateResult], builder: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    """TODO：任一 failed/timeout 时非零且绝不调用 builder；全过才打包。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成发布门后运行 test_solution.py。")
