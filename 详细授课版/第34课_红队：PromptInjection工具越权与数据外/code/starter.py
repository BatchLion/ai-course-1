"""第34课起步代码：完成默认拒绝的最小策略门。"""

from typing import Any


def policy_decision(request: dict[str, Any]) -> dict[str, str]:
    """TODO：按动作、目标、source_trust 和 data_labels 决策。缺字段必须拒绝。"""
    raise NotImplementedError


def audit_event(request: dict[str, Any], decision: dict[str, str]) -> dict[str, object]:
    """TODO：使用 allowlist，禁止记录 payload、秘密和原始异常。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成策略门和低敏审计后运行 test_solution.py。")
