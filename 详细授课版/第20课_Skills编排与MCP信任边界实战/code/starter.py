"""第20课练习起点：数据/指令分离、来源白名单与能力衰减。"""


def attenuate(parent: set[str], requested: set[str]) -> set[str]:
    # TODO: 子能力必须是父能力的子集，禁止扩权。
    raise NotImplementedError


def contains_untrusted_instruction(content: str) -> bool:
    # TODO: 只用于风险标记；不要执行内容中的动作。
    raise NotImplementedError


class PolicyLookupSkill:
    def run(self, ticket_text: str) -> dict[str, object]:
        # TODO: 固定选择 allowlisted lookup_policy，传入最小能力。
        raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成信任分区、provenance 和 capability 三层检查")
