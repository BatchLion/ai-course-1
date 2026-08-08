"""第21课练习起点：完成显式售后状态图。"""


def initial_state(ticket_id: str, text: str) -> dict[str, object]:
    return {"ticket_id": ticket_id, "text": text, "status": "received", "events": []}


def transition(state: dict[str, object], expected: str, target: str, node: str) -> dict[str, object]:
    # TODO: 不原地修改；校验来源状态；记录 node、target、version。
    raise NotImplementedError


def run_graph(state: dict[str, object], max_steps: int = 4) -> dict[str, object]:
    # TODO: received -> classified -> retrieved -> drafted -> closed，并限制循环预算。
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成状态契约、条件路由、checkpoint 和终止预算")
