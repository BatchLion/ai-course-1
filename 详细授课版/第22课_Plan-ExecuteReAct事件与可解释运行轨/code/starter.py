"""第22课练习起点：实现可解释 Agent 事件轨迹。"""


def add_event(events: list[dict[str, object]], event_type: str, **payload: object) -> None:
    # TODO: 分配从 1 开始、严格递增的 seq。
    raise NotImplementedError


def run_agent(goal: str, tools: object, max_actions: int = 2) -> dict[str, object]:
    # TODO: plan -> action -> observation/error -> decision -> finish。
    raise NotImplementedError


def validate_trace(events: list[dict[str, object]]) -> None:
    # TODO: 每个 action 必须且只能被 observation 或 tool_error 关闭。
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成成功、工具超时、动作预算三条运行轨")
