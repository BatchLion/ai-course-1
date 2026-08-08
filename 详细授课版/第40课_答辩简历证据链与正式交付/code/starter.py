"""第40课起步代码：监督真实本地子进程并透明切换同 case Mock。"""

from typing import Any


def provider_command(case_id: str, provider: str, simulate: str) -> list[str]:
    """TODO：使用当前解释器与已解析脚本路径创建无 shell 命令。"""
    raise NotImplementedError


def fallback_command(case_id: str, timeout: float) -> list[str]:
    """TODO：返回任意 cwd 可运行、同 case/同 timeout 的 Mock 命令。"""
    raise NotImplementedError


def run_demo(
    *,
    case_id: str,
    provider: str,
    timeout: float,
    simulate: str,
) -> dict[str, Any]:
    """TODO：真实运行并监督子进程；超时/失败必须非零且不伪装成功。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成本地 provider 监督与 Demo Ladder 后运行 test_solution.py。")
