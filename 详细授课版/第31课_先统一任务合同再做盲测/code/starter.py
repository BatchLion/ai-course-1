"""第31课起步代码：共同合同、确定性匿名化与泄漏检查。"""

from typing import Any


def validate_candidate_record(name: str, record: dict[str, Any]) -> None:
    """TODO：校验 answer/citations/status/trace_id，并拒绝答案中的身份泄漏。"""
    raise NotImplementedError


def build_blind_pack(
    case_id: str,
    candidates: dict[str, dict[str, Any]],
    *,
    seed: int,
) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """TODO：按 seed+case_id 稳定乱序，公开包只写 candidate-A/B/...。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成合同与盲化后，运行 test_solution.py。")
