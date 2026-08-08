"""第18课练习起点：实现默认拒绝、确认门与幂等执行。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Actor:
    actor_id: str
    role: str
    queue: str


class RefundWorkflow:
    def preview(self, actor: Actor, order: dict, amount: float, reason: str) -> dict:
        # TODO: 校验 role + queue，并生成确定性 preview_id。
        raise NotImplementedError

    def approve(self, actor: Actor, preview_id: str) -> None:
        # TODO: 只允许可信 supervisor 批准。
        raise NotImplementedError

    def execute(self, actor: Actor, preview_id: str, idempotency_key: str) -> dict:
        # TODO: 未批准默认拒绝；同 key 安全回放；不同 key 也不能再次消费已批准 preview。
        raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成 TODO 后验证 preview -> approve -> execute -> retry")
