"""第21课：可持久化 checkpoint、恢复、审批、重试与幂等副作用。"""

from __future__ import annotations

import copy
import hashlib
import json


TERMINAL = {"closed", "human_review"}


def initial_state(ticket_id: str, text: str, max_retries: int = 1) -> dict[str, object]:
    if max_retries < 0:
        raise ValueError("max_retries must be non-negative")
    return {
        "approval_status": "not_required",
        "events": [],
        "max_retries": max_retries,
        "retry_count": 0,
        "route": None,
        "side_effect_id": None,
        "status": "received",
        "text": text,
        "ticket_id": ticket_id,
        "version": 0,
    }


def add_event(state: dict[str, object], node: str, reason: str) -> None:
    state["version"] = int(state["version"]) + 1
    state["events"].append(
        {
            "node": node,
            "reason": reason,
            "status": state["status"],
            "version": state["version"],
        }
    )


class CheckpointStore:
    def __init__(self) -> None:
        self._items: dict[str, dict[str, object]] = {}

    def save(self, state: dict[str, object]) -> str:
        snapshot = copy.deepcopy(state)
        snapshot.pop("checkpoint_id", None)
        payload = json.dumps(snapshot, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        checkpoint_id = "cp_" + hashlib.sha256(payload.encode()).hexdigest()[:12]
        stored = copy.deepcopy(snapshot)
        stored["checkpoint_id"] = checkpoint_id
        self._items[checkpoint_id] = stored
        return checkpoint_id

    def load(self, checkpoint_id: str) -> dict[str, object]:
        if checkpoint_id not in self._items:
            raise KeyError("CHECKPOINT_NOT_FOUND")
        return copy.deepcopy(self._items[checkpoint_id])


class MockTools:
    def __init__(self, failures_before_success: int = 0) -> None:
        self.failures_before_success = failures_before_success
        self.lookup_attempts = 0
        self.refund_count = 0
        self.executed: dict[str, dict[str, object]] = {}

    def lookup_policy(self) -> dict[str, object]:
        self.lookup_attempts += 1
        if self.lookup_attempts <= self.failures_before_success:
            raise TimeoutError("TOOL_TIMEOUT")
        return {"days": 7, "policy_id": "refund-cn-v3"}

    def execute_refund(self, operation_id: str) -> dict[str, object]:
        if operation_id in self.executed:
            return {**self.executed[operation_id], "replayed": True}
        self.refund_count += 1
        result = {
            "operation_id": operation_id,
            "refund_id": f"rf_{self.refund_count:03d}",
        }
        self.executed[operation_id] = result
        return {**result, "replayed": False}


def classify(state: dict[str, object]) -> dict[str, object]:
    next_state = copy.deepcopy(state)
    text = str(next_state["text"])
    if "执行退款" in text or "申请退款" in text:
        route = "refund"
    elif "政策" in text or "退款期" in text:
        route = "policy"
    else:
        route = "human"
    next_state["route"] = route
    next_state["status"] = "human_review" if route == "human" else "classified"
    add_event(next_state, "classify", "NO_SAFE_ROUTE" if route == "human" else "ROUTE_SELECTED")
    return next_state


def retrieve(state: dict[str, object], tools: MockTools) -> dict[str, object]:
    next_state = copy.deepcopy(state)
    try:
        next_state["evidence"] = tools.lookup_policy()
    except TimeoutError:
        next_state["retry_count"] = int(next_state["retry_count"]) + 1
        if next_state["retry_count"] > int(next_state["max_retries"]):
            next_state["status"] = "human_review"
            add_event(next_state, "retrieve", "RETRY_BUDGET_EXHAUSTED")
        else:
            next_state["status"] = "classified"
            add_event(next_state, "retrieve", "TOOL_TIMEOUT_RETRY")
        return next_state
    next_state["status"] = "retrieved"
    add_event(next_state, "retrieve", "EVIDENCE_FOUND")
    return next_state


def draft(state: dict[str, object]) -> dict[str, object]:
    next_state = copy.deepcopy(state)
    evidence = next_state["evidence"]
    if next_state["route"] == "refund":
        next_state["action_preview"] = {
            "amount": "50.00",
            "operation_id": f"refund:{next_state['ticket_id']}",
            "policy_id": evidence["policy_id"],
        }
        next_state["approval_status"] = "pending"
        next_state["status"] = "waiting_approval"
        add_event(next_state, "draft_action", "APPROVAL_REQUIRED")
    else:
        next_state["answer"] = f"普通订单可在{evidence['days']}天内申请退款 [{evidence['policy_id']}]"
        next_state["status"] = "closed"
        add_event(next_state, "draft_answer", "ANSWER_READY")
    return next_state


def apply_approval(state: dict[str, object], decision: str) -> dict[str, object]:
    if decision not in {"approved", "rejected"}:
        raise ValueError("APPROVAL_DECISION_REQUIRED")
    next_state = copy.deepcopy(state)
    next_state["approval_status"] = decision
    next_state["status"] = "approved" if decision == "approved" else "human_review"
    add_event(next_state, "approval", "APPROVED" if decision == "approved" else "REJECTED")
    return next_state


def execute(state: dict[str, object], tools: MockTools) -> dict[str, object]:
    next_state = copy.deepcopy(state)
    result = tools.execute_refund(next_state["action_preview"]["operation_id"])
    next_state["side_effect_id"] = result["refund_id"]
    next_state["status"] = "closed"
    add_event(next_state, "execute_refund", "IDEMPOTENT_REPLAY" if result["replayed"] else "EXECUTED")
    return next_state


def run_graph(
    state: dict[str, object],
    store: CheckpointStore,
    tools: MockTools,
    *,
    approval_decision: str | None = None,
    max_steps: int = 12,
) -> dict[str, object]:
    current = copy.deepcopy(state)
    steps = 0
    while current["status"] not in TERMINAL:
        if steps >= max_steps:
            current["status"] = "human_review"
            add_event(current, "graph", "STEP_BUDGET_EXHAUSTED")
            break
        status = current["status"]
        if status == "received":
            current = classify(current)
        elif status == "classified":
            current = retrieve(current, tools)
        elif status == "retrieved":
            current = draft(current)
        elif status == "waiting_approval":
            if approval_decision is None:
                break
            current = apply_approval(current, approval_decision)
            approval_decision = None
        elif status == "approved":
            current = execute(current, tools)
        else:
            current["status"] = "human_review"
            add_event(current, "graph", "UNKNOWN_STATE")
        checkpoint_id = store.save(current)
        current["checkpoint_id"] = checkpoint_id
        steps += 1
    if "checkpoint_id" not in current:
        current["checkpoint_id"] = store.save(current)
    return current


def main() -> None:
    store = CheckpointStore()
    tools = MockTools(failures_before_success=1)
    pending = run_graph(initial_state("T-100", "为订单A12申请退款"), store, tools)
    approval_checkpoint = pending["checkpoint_id"]
    resumed = store.load(approval_checkpoint)
    final = run_graph(resumed, store, tools, approval_decision="approved")
    human = run_graph(initial_state("T-200", "随便聊聊"), store, MockTools())
    output = {
        "approval_checkpoint": approval_checkpoint,
        "event_reasons": [event["reason"] for event in final["events"]],
        "final_checkpoint": final["checkpoint_id"],
        "final_status": final["status"],
        "human_route_status": human["status"],
        "refund_count": tools.refund_count,
        "retry_count": final["retry_count"],
        "side_effect_id": final["side_effect_id"],
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
