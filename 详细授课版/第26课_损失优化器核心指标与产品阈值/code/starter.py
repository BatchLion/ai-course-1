"""第26课练习起点：从概率到指标，再从阈值到产品动作。"""


LABELS = ("refund", "complaint", "other")


def cross_entropy(samples: list[dict[str, object]]) -> float:
    # TODO: 对真实类别概率计算平均 -log(p)，先验证概率分布。
    raise NotImplementedError


def classification_metrics(samples: list[dict[str, object]]) -> dict[str, object]:
    # TODO: 混淆矩阵、逐类 precision/recall/F1、macro-F1、accuracy。
    raise NotImplementedError


def route_actions(samples: list[dict[str, object]], thresholds: dict[str, float]) -> dict[str, int]:
    # TODO: auto_route / clarify / human_review，并统计容量。
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("先固定 validation 样本和阈值版本，再比较产品动作")
