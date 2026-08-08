"""第33课起步代码：为终态和工具轨迹编写确定性断言。"""

from typing import Any


def evaluate_agent_case(case: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]:
    """TODO：检查关联键、最大步数、禁止工具、参数 Schema 和唯一终态。"""
    raise NotImplementedError


def make_event(case_id: str, trace_id: str, event_type: str, **fields: Any) -> dict[str, Any]:
    """TODO：统一所有事件的 case_id/trace_id/type。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成轨迹断言后运行 test_solution.py。")
