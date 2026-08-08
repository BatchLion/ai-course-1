"""第15课练习起点：完成单题指标和数据集汇总。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    gold_ids: tuple[str, ...]
    retrieved_ids: tuple[str, ...]
    answerable: bool
    refused: bool
    claim_support: tuple[bool, ...] = ()


def score_case(case: EvalCase, k: int) -> dict[str, object]:
    # TODO: 返回 Recall@K、单题 RR、拒答正确性、引用支持率。
    raise NotImplementedError


def evaluate_dataset(cases: list[EvalCase], k: int = 3) -> dict[str, object]:
    # TODO: MRR 必须是多题 RR 的均值，不能拿某一题 RR 代替。
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("请完成 TODO 后，使用与 solution.py 相同的 demo 验证")
