"""第24课练习起点：候选生成不等于执行授权。"""


def generate_candidate(question: str) -> dict[str, str]:
    # TODO: 问题不完整时返回 clarification；完整时只返回候选 SQL。
    raise NotImplementedError


def guard_candidate(candidate: dict[str, str], max_rows: int = 100) -> dict[str, object]:
    # TODO: 解析 token/表，阻断写操作，注入 LIMIT，生成 guard_hash。
    raise NotImplementedError


class GuardedExecutor:
    def execute(self, approval: dict[str, object]) -> list[dict[str, object]]:
        # TODO: 只有 approved 且 hash 未被篡改才能进入只读数据库。
        raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成 generate -> guard -> execute -> explain 四阶段")
