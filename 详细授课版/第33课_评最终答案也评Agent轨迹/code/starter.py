"""第33课起步代码：实现结果、尝试、恢复和证据四类断言。"""

from typing import Any


def validate_tool_event(event: dict[str, Any], expected_attempt: int) -> None:
    """TODO：校验工具、参数、attempt、outcome 与关联键。"""
    raise NotImplementedError


def evaluate_agent_case(case: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]:
    """TODO：检查恢复上限、最终答案/拒答、唯一终态和安全 evidence_ref。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成轨迹与结果断言后运行 test_solution.py。")
