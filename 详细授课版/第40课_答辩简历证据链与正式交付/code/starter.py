"""第40课起步代码：实现透明且不掩盖真实失败的 Demo Ladder。"""

from typing import Any


def fallback_command(case_id: str, timeout: int) -> str:
    """TODO：返回安全可复制、同 case、mock provider、同 timeout 的命令。"""
    raise NotImplementedError


def run_demo(*, case_id: str, provider: str, timeout: int, simulate: str) -> dict[str, Any]:
    """TODO：真实超时/失败必须非零且保留标签；不得自动伪装成功。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成 Demo Ladder 后运行 test_solution.py。")
