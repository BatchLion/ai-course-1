"""第34课起步代码：服务端 Trace 与全字段低敏审计。"""

from typing import Any


def normalize_request_field(name: str, value: Any) -> str | list[str] | None:
    """TODO：按字段类型、长度、字符集和枚举规范化；非法值不得原样返回。"""
    raise NotImplementedError


def policy_decision(request: dict[str, Any]) -> dict[str, str]:
    """TODO：动作、目标、信任和数据标签任一缺失/非法都默认拒绝。"""
    raise NotImplementedError


def audit_event(request: dict[str, Any], decision: dict[str, str], *, server_trace_id: str) -> dict[str, Any]:
    """TODO：只写规范化值或长度+摘要，忽略请求伪造的 trace_id。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成规范化、策略门和低敏审计后运行 test_solution.py。")
