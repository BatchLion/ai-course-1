"""第13课练习起点：补齐引用闭包与三类生成前拒答。"""


def validate_answer(answer: dict, retrieved: list[dict]) -> dict:
    # TODO: 引用只能来自当前 retrieved，可答/拒答状态必须自洽。
    raise NotImplementedError


def evidence_problem(retrieved: list[dict], threshold: float) -> str | None:
    # TODO: 区分 no_evidence、low_score 和 conflicting_evidence。
    raise NotImplementedError


def run_rag(retrieved: list[dict], generator, threshold: float = 0.6) -> dict:
    # TODO: 证据不合格时不得调用自由生成。
    raise NotImplementedError
