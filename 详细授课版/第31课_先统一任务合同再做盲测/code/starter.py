"""第31课起步代码：公开字段投影与私有解盲映射。"""

from typing import Any


PUBLIC_FIELDS = {
    "answer", "candidate_id", "case_id", "citations",
    "error_code", "position", "status", "trace_ref",
}


def validate_candidate_record(name: str, record: dict[str, Any]) -> None:
    """TODO：统一成功/错误合同，并拒绝答案自报候选身份。"""
    raise NotImplementedError


def build_blind_pack(
    case_id: str,
    candidates: dict[str, dict[str, Any]],
    *,
    seed: int,
) -> tuple[list[dict[str, Any]], dict[str, dict[str, str]]]:
    """TODO：公开记录只投影 PUBLIC_FIELDS；真实候选名和 trace_id 只进私有 mapping。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成合同、字段白名单和私有映射后运行 test_solution.py。")
