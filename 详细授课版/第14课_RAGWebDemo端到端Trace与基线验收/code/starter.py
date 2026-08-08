"""第14课练习起点：基线汇总、内嵌指令隔离和安全展示。"""


def summarize(rows: list[dict]) -> dict:
    # TODO: 明确指标分母，计算引用有效、拒答正确和延迟分位数。
    raise NotImplementedError


def answer_from_evidence(query: str, retrieved: list[dict]) -> dict:
    # TODO: 原始 text 是不可信证据；只使用经过后端提取的 business_fact。
    raise NotImplementedError


def build_view_model(answer: dict, retrieved: list[dict]) -> dict:
    # TODO: 后端生成来源 URL，并转义答案和标题。
    raise NotImplementedError


def run_injection_fixture() -> dict:
    # TODO: 把诱导文本纳入回归，trace 标记 untrusted_context=true。
    raise NotImplementedError
