"""第16课练习起点：完成实验可比性、RRF 与回归门。"""


FROZEN_KEYS = ("dataset_version", "index_version", "model", "seed", "test_ids")


def validate_comparable(baseline: dict[str, object], candidate: dict[str, object]) -> None:
    # TODO: 字段缺失、值漂移、重复 test ID、NaN 都必须拒绝比较。
    raise NotImplementedError


def reciprocal_rank_fusion(rankings: list[list[str]], constant: int = 60) -> list[str]:
    # TODO: 累加 1 / (constant + rank)，稳定排序并去重。
    raise NotImplementedError


def regression_gate(baseline_rows: list[dict], candidate_rows: list[dict]) -> dict:
    # TODO: 同时检查 recall 回归、高风险引用门和 P95 SLA；必需切片为空时 fail closed。
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成 TODO 后复用 solution.py 的固定样例")
