"""第01课：用确定性 Mock 建立可验证的最小 LLM 调用链。"""

from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass(frozen=True)
class LLMReply:
    goal: str
    constraints: tuple[str, ...]
    questions: tuple[str, ...]


class MockLLMClient:
    """只模拟本课所需契约，并允许测试调用次数。"""

    def __init__(self) -> None:
        self.call_count = 0

    def generate(self, prompt: str) -> LLMReply:
        if not prompt.strip():
            raise ValueError("prompt must not be empty")
        if "CONTRACT:v1" not in prompt:
            raise ValueError("unsupported prompt contract")
        self.call_count += 1
        goal = prompt.split("GOAL:", 1)[1].splitlines()[0].strip()
        return LLMReply(
            goal=goal,
            constraints=("仅依据提供的上下文", "缺失信息必须标记待确认"),
            questions=("验收标准是什么？",),
        )


def build_prompt(goal: str, context: str) -> str:
    goal = goal.strip()
    context = context.strip()
    if not goal:
        raise ValueError("goal must not be empty")
    if not context:
        raise ValueError("context is required")
    return "\n".join(("CONTRACT:v1", f"GOAL:{goal}", f"CONTEXT:{context}"))


def run_assistant(goal: str, context: str, client: MockLLMClient) -> dict:
    reply = client.generate(build_prompt(goal, context))
    return {
        "contract_version": "v1",
        "result": {
            "constraints": list(reply.constraints),
            "goal": reply.goal,
            "questions": list(reply.questions),
        },
        "status": "ok",
    }


def main() -> None:
    result = run_assistant(
        "缩短退款处理时间",
        "当前平均处理时间为48小时，目标客户为已提交退款申请的用户。",
        MockLLMClient(),
    )
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
