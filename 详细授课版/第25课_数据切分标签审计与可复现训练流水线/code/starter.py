"""第25课练习起点：先审计与切分，再训练简单 Baseline。"""


def audit_records(records: list[dict[str, str]]) -> dict[str, object]:
    # TODO: 输出重复文本、标签冲突、PII 和样本数。
    raise NotImplementedError


def group_split(records: list[dict[str, str]], seed: int = 17) -> dict[str, list[dict[str, str]]]:
    # TODO: 同一 group_id 只能进入一个集合；固定 seed 结果稳定。
    raise NotImplementedError


def build_manifest(records: list[dict[str, str]], split: dict, seed: int) -> dict[str, object]:
    # TODO: 绑定数据哈希、标签映射、切分策略、seed 和 train IDs。
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("先修完审计问题，再训练 Keyword Baseline")
