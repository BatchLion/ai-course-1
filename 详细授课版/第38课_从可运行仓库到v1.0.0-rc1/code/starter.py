"""第38课起步代码：真实本地门、必需清单与安全 RC 打包。"""

from dataclasses import dataclass
from typing import Any, Callable


REQUIRED_GATES = ("doctor", "links", "quality", "secrets", "security", "tests")


@dataclass(frozen=True)
class GateSpec:
    name: str
    command: tuple[str, ...]
    timeout_seconds: float


def run_gate(spec: GateSpec) -> dict[str, Any]:
    """TODO：用参数数组执行真实本地子进程，失败/超时返回稳定状态。"""
    raise NotImplementedError


def package_release(version: str, tag: str, files: dict[str, bytes]) -> dict[str, Any]:
    """TODO：校验安全路径、秘密、非空文件、manifest 和 tag/version 绑定。"""
    raise NotImplementedError


def run_release(gates: list[dict[str, Any]], builder: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    """TODO：缺少任一 REQUIRED_GATES 或任一门非 passed 时禁止调用 builder。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成真实发布门和安全打包后运行 test_solution.py。")
