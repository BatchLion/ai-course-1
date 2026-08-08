"""第01课练习起点：补齐 Prompt 契约与缺少上下文的失败策略。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class LLMReply:
    goal: str
    constraints: tuple[str, ...]
    questions: tuple[str, ...]


class MockLLMClient:
    def generate(self, prompt: str) -> LLMReply:
        # TODO: 校验契约版本，并返回只依赖输入的确定性结果。
        raise NotImplementedError


def build_prompt(goal: str, context: str) -> str:
    # TODO: 拒绝空目标和缺失的必需上下文，写入 CONTRACT:v1。
    raise NotImplementedError


def run_assistant(goal: str, context: str, client: MockLLMClient) -> dict:
    # TODO: 只通过 client.generate 调用模型，并返回稳定业务对象。
    raise NotImplementedError
