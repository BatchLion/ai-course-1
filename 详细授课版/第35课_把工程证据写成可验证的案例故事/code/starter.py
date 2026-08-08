"""第35课起步代码：检查案例真实性与证据引用。"""

from typing import Any


def safe_relative_ref(value: Any) -> bool:
    """TODO：只允许包内 POSIX 相对路径，拒绝绝对路径、反斜杠和 ..。"""
    raise NotImplementedError


def validate_projects(
    projects: list[dict[str, Any]],
    evidence_files: dict[str, dict[str, str]],
) -> list[str]:
    """TODO：检查状态、上游/个人贡献、版本、断链和无证据数字。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成证据检查器后运行 test_solution.py。")
