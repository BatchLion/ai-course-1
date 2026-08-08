"""第21课练习起点：实现可恢复 Support Graph。"""


def initial_state(ticket_id: str, text: str, max_retries: int = 1) -> dict[str, object]:
    # TODO: 定义可序列化状态、审批、重试和副作用字段。
    raise NotImplementedError


class CheckpointStore:
    def save(self, state: dict[str, object]) -> str:
        # TODO: 深拷贝保存内容寻址 snapshot。
        raise NotImplementedError

    def load(self, checkpoint_id: str) -> dict[str, object]:
        # TODO: 返回独立副本，支持进程重启后的恢复语义。
        raise NotImplementedError


def run_graph(state: dict, store: CheckpointStore, tools: object, *, approval_decision: str | None = None) -> dict:
    # TODO: classify/retrieve/retry/draft/approval/execute/human_review；每步 checkpoint。
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成超时重试、审批中断恢复和幂等副作用测试")
