"""第05课练习起点：构造完整参数矩阵并比较预算策略。"""


def token_estimate(text: str) -> int:
    # TODO: 明确这是教学估算，并拒绝空输入。
    raise NotImplementedError


def run_case(text: str, temperature: float, max_output: int) -> dict:
    # TODO: 返回参数、估算、截断和 schema_valid 指标。
    raise NotImplementedError


def parameter_matrix(text: str) -> list[dict]:
    # TODO: 生成3×3组合，不得为不同参数偷换输入。
    raise NotImplementedError


def compare_budget_strategies(text: str, max_chars: int) -> dict:
    # TODO: 比较直接截断与先提取目标/约束的字段保留情况。
    raise NotImplementedError
