"""第28课练习起点：公平配对比较和发布决策。"""


FROZEN_KEYS = ("dataset_hash", "test_ids", "preprocess_version", "label_mapping", "metric_version")


def validate_paired_runs(baseline: dict[str, object], candidate: dict[str, object]) -> None:
    # TODO: test IDs、文本/预处理、标签映射和指标代码必须完全相同。
    raise NotImplementedError


def paired_compare(baseline: dict, candidate: dict, truth: dict[str, str]) -> dict[str, int]:
    # TODO: 逐题计算 candidate win/loss/tie，而不是只看两个总分。
    raise NotImplementedError


def release_decision(baseline: dict, candidate: dict, truth: dict, costs: dict) -> dict[str, object]:
    # TODO: 同时检查整体增益、关键 slice、P95、成本和 rollback。
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("公平协议未验证前，禁止输出 Adopt/Pilot/Reject")
