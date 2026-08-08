"""第22课：最小化事件、安全原因码、检查点与确定性重放。"""

from __future__ import annotations

import copy
import hashlib
import json
import re


REASON_CODES = {
    "PLAN_READY",
    "TOOL_STARTED",
    "TOOL_SUCCEEDED",
    "TOOL_TIMEOUT",
    "ANSWER_READY",
    "RUN_COMPLETED",
    "ACTION_BUDGET_EXCEEDED",
}
ALLOWED_DETAIL_KEYS = {
    "action_id",
    "intent",
    "policy_days",
    "policy_id",
    "result_code",
    "tool",
}
SAFE_EVENT_KEYS = {"details", "node", "reason_code", "replay", "run_id", "seq", "status", "ts_ms"}


def redact_text(value: str) -> str:
    """对即使获准记录的字符串再做一层确定性脱敏。"""
    value = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]", value)
    value = re.sub(r"(?<!\d)1\d{10}(?!\d)", "[REDACTED_PHONE]", value)
    value = re.sub(r"(?i)bearer\s+[a-z0-9._-]+", "Bearer [REDACTED_TOKEN]", value)
    return value


def _safe_details(details: dict[str, object]) -> dict[str, object]:
    unknown = set(details) - ALLOWED_DETAIL_KEYS
    if unknown:
        raise ValueError(f"UNSAFE_DETAIL_FIELDS:{','.join(sorted(unknown))}")
    safe: dict[str, object] = {}
    for key, value in details.items():
        if not isinstance(value, (str, int, bool)) or isinstance(value, float):
            raise ValueError(f"UNSAFE_DETAIL_TYPE:{key}")
        safe[key] = redact_text(value) if isinstance(value, str) else value
    return safe


def emit_event(
    events: list[dict[str, object]],
    *,
    run_id: str,
    node: str,
    status: str,
    reason_code: str,
    details: dict[str, object] | None = None,
) -> None:
    if reason_code not in REASON_CODES:
        raise ValueError("UNKNOWN_REASON_CODE")
    events.append(
        {
            "details": _safe_details(details or {}),
            "node": node,
            "reason_code": reason_code,
            "replay": False,
            "run_id": run_id,
            "seq": len(events) + 1,
            "status": status,
            "ts_ms": 1_000 + len(events) * 10,
        }
    )


class TraceStore:
    """进程内内容寻址检查点；存取时深拷贝，避免调用方篡改。"""

    def __init__(self) -> None:
        self._snapshots: dict[str, list[dict[str, object]]] = {}

    def save(self, events: list[dict[str, object]]) -> str:
        validate_trace(events)
        encoded = json.dumps(events, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        checkpoint_id = "trace_" + hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:12]
        self._snapshots[checkpoint_id] = copy.deepcopy(events)
        return checkpoint_id

    def load(self, checkpoint_id: str) -> list[dict[str, object]]:
        if checkpoint_id not in self._snapshots:
            raise KeyError("CHECKPOINT_NOT_FOUND")
        return copy.deepcopy(self._snapshots[checkpoint_id])


class MockTools:
    def __init__(self, *, fail_lookup: bool = False) -> None:
        self.fail_lookup = fail_lookup

    def lookup_policy(self, topic: str) -> dict[str, object]:
        if self.fail_lookup:
            raise TimeoutError("TOOL_TIMEOUT")
        return {"days": 7, "policy_id": "refund-cn-v3", "topic": topic}


def run_agent(goal: str, tools: MockTools, max_actions: int = 2) -> dict[str, object]:
    """原始 goal 只参与意图选择，绝不进入事件或检查点。"""
    run_id = "run_" + hashlib.sha256(goal.encode("utf-8")).hexdigest()[:8]
    events: list[dict[str, object]] = []
    emit_event(events, run_id=run_id, node="plan", status="ok", reason_code="PLAN_READY", details={"intent": "refund_policy"})
    if max_actions < 2:
        emit_event(events, run_id=run_id, node="plan", status="failed", reason_code="ACTION_BUDGET_EXCEEDED", details={"result_code": "ACTION_BUDGET_EXCEEDED"})
        return {"answer": None, "events": events, "status": "failed"}

    emit_event(events, run_id=run_id, node="lookup", status="started", reason_code="TOOL_STARTED", details={"action_id": "a1", "tool": "lookup_policy"})
    try:
        policy = tools.lookup_policy("refund")
    except TimeoutError:
        emit_event(events, run_id=run_id, node="lookup", status="failed", reason_code="TOOL_TIMEOUT", details={"action_id": "a1", "result_code": "TOOL_TIMEOUT", "tool": "lookup_policy"})
        return {"answer": None, "events": events, "status": "failed"}
    emit_event(
        events,
        run_id=run_id,
        node="lookup",
        status="ok",
        reason_code="TOOL_SUCCEEDED",
        details={"action_id": "a1", "policy_days": int(policy["days"]), "policy_id": str(policy["policy_id"]), "result_code": "OK", "tool": "lookup_policy"},
    )
    answer = f"普通订单可在{policy['days']}天内申请退款 [{policy['policy_id']}]"
    emit_event(events, run_id=run_id, node="compose", status="ok", reason_code="ANSWER_READY", details={"policy_days": int(policy["days"]), "policy_id": str(policy["policy_id"])})
    emit_event(events, run_id=run_id, node="finish", status="completed", reason_code="RUN_COMPLETED", details={"result_code": "OK"})
    return {"answer": answer, "events": events, "status": "completed"}


def validate_trace(events: list[dict[str, object]]) -> None:
    if not events or [event.get("seq") for event in events] != list(range(1, len(events) + 1)):
        raise ValueError("NON_MONOTONIC_SEQUENCE")
    run_ids = {event.get("run_id") for event in events}
    if len(run_ids) != 1:
        raise ValueError("MIXED_RUN_IDS")
    open_actions: set[str] = set()
    for event in events:
        if set(event) != SAFE_EVENT_KEYS:
            raise ValueError("UNSAFE_EVENT_FIELDS")
        if event["reason_code"] not in REASON_CODES:
            raise ValueError("UNKNOWN_REASON_CODE")
        if not isinstance(event["ts_ms"], int) or not isinstance(event["replay"], bool):
            raise ValueError("INVALID_EVENT_TYPE")
        _safe_details(dict(event["details"]))
        reason = event["reason_code"]
        action_id = event["details"].get("action_id")
        if reason == "TOOL_STARTED":
            if action_id in open_actions:
                raise ValueError("DUPLICATE_ACTION_START")
            open_actions.add(str(action_id))
        elif reason in {"TOOL_SUCCEEDED", "TOOL_TIMEOUT"}:
            if str(action_id) not in open_actions:
                raise ValueError("ORPHAN_TOOL_RESULT")
            open_actions.remove(str(action_id))
    if open_actions:
        raise ValueError("ACTION_WITHOUT_RESULT")


def replay_events(store: TraceStore, checkpoint_id: str) -> list[dict[str, object]]:
    events = store.load(checkpoint_id)
    for event in events:
        event["replay"] = True
    validate_trace(events)
    return events


def replay_answer(events: list[dict[str, object]]) -> str | None:
    validate_trace(events)
    ready = [event for event in events if event["reason_code"] == "ANSWER_READY"]
    if not ready:
        return None
    details = ready[-1]["details"]
    return f"普通订单可在{details['policy_days']}天内申请退款 [{details['policy_id']}]"


def main() -> None:
    sensitive_goal = "回答 alice@example.com、13800138000 的退款期；Bearer secret-123"
    success = run_agent(sensitive_goal, MockTools())
    failure = run_agent(sensitive_goal, MockTools(fail_lookup=True))
    store = TraceStore()
    checkpoint_id = store.save(success["events"])
    replayed = replay_events(store, checkpoint_id)
    output = {
        "checkpoint_id": checkpoint_id,
        "failure_reason": failure["events"][-1]["reason_code"],
        "logged_sensitive_value": any(secret in json.dumps(success["events"], ensure_ascii=False) for secret in ("alice@example.com", "13800138000", "secret-123")),
        "reason_codes": [event["reason_code"] for event in success["events"]],
        "replay_preserved_timestamps": [event["ts_ms"] for event in replayed] == [event["ts_ms"] for event in success["events"]],
        "replayed_answer": replay_answer(replayed),
        "status": success["status"],
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
