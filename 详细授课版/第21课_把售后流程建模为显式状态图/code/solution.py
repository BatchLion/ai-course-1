"""第21课：显式、可恢复、幂等且有步数预算的售后状态图。"""

from __future__ import annotations

import copy
import hashlib
import json


def initial_state(ticket_id: str, text: str) -> dict[str, object]:
    return {
        "completed_nodes": [],
        "events": [],
        "status": "received",
        "text": text,
        "ticket_id": ticket_id,
        "version": 0,
    }


def _transition(state: dict[str, object], node: str, expected: str, target: str, updates: dict[str, object]) -> dict[str, object]:
    if node in state["completed_nodes"]:
        return copy.deepcopy(state)
    if state["status"] != expected:
        raise ValueError(f"INVALID_TRANSITION:{state['status']}->{node}")
    next_state = copy.deepcopy(state)
    next_state.update(updates)
    next_state["status"] = target
    next_state["version"] = int(state["version"]) + 1
    next_state["completed_nodes"].append(node)
    next_state["events"].append({"node": node, "to": target, "version": next_state["version"]})
    return next_state


def classify(state: dict[str, object]) -> dict[str, object]:
    route = "policy" if "政策" in str(state["text"]) or "退款期" in str(state["text"]) else "human"
    return _transition(state, "classify", "received", "classified", {"route": route})


def retrieve(state: dict[str, object]) -> dict[str, object]:
    docs = ["policy-refund-cn-v3"] if state.get("route") == "policy" else []
    return _transition(state, "retrieve", "classified", "retrieved", {"document_ids": docs})


def draft(state: dict[str, object]) -> dict[str, object]:
    if state.get("document_ids"):
        answer = "普通订单可在7天内申请退款 [policy-refund-cn-v3]"
    else:
        answer = "资料不足，转人工处理"
    return _transition(state, "draft", "retrieved", "drafted", {"draft": answer})


def close_case(state: dict[str, object]) -> dict[str, object]:
    return _transition(state, "close", "drafted", "closed", {})


def run_graph(state: dict[str, object], max_steps: int = 4) -> dict[str, object]:
    handlers = {
        "received": classify,
        "classified": retrieve,
        "retrieved": draft,
        "drafted": close_case,
    }
    current = copy.deepcopy(state)
    steps = 0
    while current["status"] != "closed":
        if steps >= max_steps:
            raise RuntimeError("STEP_BUDGET_EXCEEDED")
        handler = handlers.get(str(current["status"]))
        if handler is None:
            raise ValueError(f"UNKNOWN_STATE:{current['status']}")
        current = handler(current)
        steps += 1
    return current


def checkpoint_id(state: dict[str, object]) -> str:
    payload = json.dumps(state, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return "cp_" + hashlib.sha256(payload.encode()).hexdigest()[:12]


def main() -> None:
    final = run_graph(initial_state("T-100", "延保订单的退款期政策是什么？"))
    output = {
        "checkpoint_id": checkpoint_id(final),
        "completed_nodes": final["completed_nodes"],
        "draft": final["draft"],
        "event_count": len(final["events"]),
        "final_status": final["status"],
        "route": final["route"],
        "version": final["version"],
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
