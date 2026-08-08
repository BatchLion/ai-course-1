"""第13课练习起点：严格Schema、引用闭包与拒答Trace。"""


def validate_retrieved(retrieved: list[dict]) -> None:
    # TODO: citation_id唯一，score为0到1有限数，facts为对象。
    raise NotImplementedError


def validate_answer(answer: dict, retrieved: list[dict]) -> dict:
    # TODO: 严格验证字段集合、bool/str/list类型、引用闭包和状态一致性。
    raise NotImplementedError


def evidence_problem(retrieved: list[dict], threshold: float) -> str | None:
    # TODO: 区分no_evidence、low_score和conflicting_evidence。
    raise NotImplementedError


def run_rag(retrieved: list[dict], generator, threshold: float = 0.6) -> dict:
    # TODO: 证据不合格时不得生成；result和trace使用同一个refusal_reason。
    raise NotImplementedError
