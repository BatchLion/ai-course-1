"""第05课：可复算的参数矩阵与上下文预算策略对照。"""

from __future__ import annotations

import json
from itertools import product


def token_estimate(text: str) -> int:
    if not isinstance(text, str) or not text:
        raise ValueError("text must not be empty")
    return max(1, len(text) // 3)


def run_case(text: str, temperature: float, max_output: int) -> dict:
    if not 0.0 <= temperature <= 1.0:
        raise ValueError("temperature must be between 0 and 1")
    if max_output <= 0:
        raise ValueError("max_output must be positive")
    expected = text + "｜结构化结果"
    output = expected[:max_output]
    return {
        "max_output": max_output,
        "schema_valid": "结构化结果" in output,
        "temperature": temperature,
        "token_estimate_in": token_estimate(text),
        "truncated": len(expected) > max_output,
    }


def parameter_matrix(text: str) -> list[dict]:
    return [
        run_case(text, temperature, max_output)
        for temperature, max_output in product((0.0, 0.5, 1.0), (8, 16, 32))
    ]


def compare_budget_strategies(text: str, max_chars: int) -> dict:
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    fields = {}
    for part in text.split("；"):
        if "：" in part:
            key, value = part.split("：", 1)
            fields[key] = value
    required = ("目标", "约束")
    if any(key not in fields for key in required):
        raise ValueError("text must contain 目标 and 约束")
    direct = text[:max_chars]
    extracted = "；".join(f"{key}：{fields[key]}" for key in required)[:max_chars]
    return {
        "direct_preserved": [key for key in ("背景", "目标", "约束") if f"{key}：" in direct],
        "extract_preserved": [key for key in required if f"{key}：" in extracted],
        "over_budget": len(text) > max_chars,
    }


def build_report() -> dict:
    text = "退款需求与约束"
    rows = parameter_matrix(text)
    long_text = "背景：用户多次来电询问退款进度；目标：缩短退款时间；约束：仅依据订单记录"
    return {
        "budget": compare_budget_strategies(long_text, 24),
        "case_count": len(rows),
        "input_token_estimate": token_estimate(text),
        "schema_valid_cases": sum(row["schema_valid"] for row in rows),
        "truncated_cases": sum(row["truncated"] for row in rows),
    }


def main() -> None:
    print(json.dumps(build_report(), ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
