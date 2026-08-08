"""第28课练习起点：公平配对与多维发布门。"""


def test_content_hash(cases):
    # TODO: 验证 test ID 唯一，并由完整 case 内容与顺序计算 SHA-256。
    raise NotImplementedError("实现内容寻址 test set")


def validate_paired_runs(cases, baseline, candidate):
    # TODO: 校验冻结字段、内容哈希、唯一/完整 prediction ID 集合与标签合同。
    raise NotImplementedError("实现公平比较守卫")


def paired_compare(cases, baseline, candidate):
    # TODO: 按 case_id 建索引逐题配对，输出每题 outcome 与 win/loss/tie 计数。
    raise NotImplementedError("实现逐 case 比较")


def release_decision(cases, baseline, candidate, costs, episodes, deployment, gates=None):
    # TODO: 同时应用质量、关键 slice、延迟、月成本、episode 回归和已验证 rollback 门。
    raise NotImplementedError("实现多维发布决策")


if __name__ == "__main__":
    print("TODO: 完成后运行 python3 solution.py 对照 expected_output.json")
