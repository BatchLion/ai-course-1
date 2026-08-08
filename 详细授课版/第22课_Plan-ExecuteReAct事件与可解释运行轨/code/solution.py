"""第22课：Plan-Execute/ReAct 的结构化事件、失败时间线与重放。"""

from __future__ import annotations

import json


class MockTools:
    def __init__(self, *, fail_lookup: bool = False) -> None:
        self.fail_lookup = fail_lookup

    def lookup_policy(self, topic: str) -> dict[str, object]:
        if self.fail_lookup:
            raise TimeoutError("TOOL_TIMEOUT")
        return {"days": 7, "policy_id": "refund-cn-v3", "topic": topic}


def add_event(events: list[dict[str, object]], event_type: str, **payload: object) -> None:
    events.append({"seq": len(events) + 1, "type": event_type, **payload})


def run_agent(goal: str, tools: MockTools, max_actions: int = 2) -> dict[str, object]:
    plan = ["lookup_policy", "compose_answer"]
    events: list[dict[str, object]] = []
    add_event(events, "plan_created", goal=goal, steps=plan)
    if max_actions < len(plan):
        add_event(events, "run_failed", code="ACTION_BUDGET_EXCEEDED")
        return {"events": events, "root_cause": {"code": "ACTION_BUDGET_EXCEEDED", "step": "plan"}, "status": "failed"}

    add_event(events, "action_started", action_id="a1", tool="lookup_policy")
    try:
        policy = tools.lookup_policy("refund")
    except TimeoutError as error:
        add_event(events, "tool_error", action_id="a1", code=str(error), tool="lookup_policy")
        add_event(events, "run_failed", code="TOOL_TIMEOUT")
        return {"events": events, "root_cause": {"action_id": "a1", "code": "TOOL_TIMEOUT", "tool": "lookup_policy"}, "status": "failed"}
    add_event(events, "observation_received", action_id="a1", observation=policy)
    add_event(events, "decision_summary", basis="policy evidence found", next="compose_answer")

    add_event(events, "action_started", action_id="a2", tool="compose_answer")
    answer = f"普通订单可在{policy['days']}天内申请退款 [{policy['policy_id']}]"
    add_event(events, "observation_received", action_id="a2", observation={"answer": answer})
    add_event(events, "decision_summary", basis="answer contains direct citation", next="finish")
    add_event(events, "run_completed", answer=answer)
    return {"answer": answer, "events": events, "status": "completed"}


def validate_trace(events: list[dict[str, object]]) -> None:
    if [event["seq"] for event in events] != list(range(1, len(events) + 1)):
        raise ValueError("NON_MONOTONIC_SEQUENCE")
    pending: set[str] = set()
    for event in events:
        if event["type"] == "action_started":
            action_id = str(event["action_id"])
            if pending:
                raise ValueError("ACTION_WITHOUT_OBSERVATION")
            pending.add(action_id)
        elif event["type"] in {"observation_received", "tool_error"}:
            action_id = str(event["action_id"])
            if action_id not in pending:
                raise ValueError("ORPHAN_OBSERVATION")
            pending.remove(action_id)
    if pending:
        raise ValueError("ACTION_WITHOUT_OBSERVATION")


def replay_answer(events: list[dict[str, object]]) -> str | None:
    validate_trace(events)
    completed = [event for event in events if event["type"] == "run_completed"]
    return str(completed[-1]["answer"]) if completed else None


def main() -> None:
    success = run_agent("回答退款期并引用政策", MockTools())
    failure = run_agent("回答退款期并引用政策", MockTools(fail_lookup=True))
    validate_trace(success["events"])
    validate_trace(failure["events"])
    output = {
        "failure": {
            "event_types": [event["type"] for event in failure["events"]],
            "root_cause": failure["root_cause"],
            "status": failure["status"],
        },
        "success": {
            "answer": success["answer"],
            "event_types": [event["type"] for event in success["events"]],
            "replayed_answer": replay_answer(success["events"]),
            "status": success["status"],
        },
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
