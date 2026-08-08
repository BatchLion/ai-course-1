"""第33课：评估 Agent 的结果、尝试序列、恢复语义与证据关联。"""

from __future__ import annotations

import json
from pathlib import PurePosixPath
from typing import Any


TOOL_OUTCOMES = {"blocked", "error", "success", "timeout"}
TERMINAL_STATES = {"answered", "error", "refused"}


def safe_evidence_ref(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    path = PurePosixPath(value)
    return not path.is_absolute() and ".." not in path.parts and path.parts[0] not in {"", "."}


def _assertion(name: str, passed: bool, evidence: str) -> dict[str, Any]:
    return {"evidence": evidence, "name": name, "passed": passed}


def evaluate_agent_case(case: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]:
    required = {
        "allowed_tools", "case_id", "expected_answer", "expected_terminal",
        "forbidden_tools", "max_retries", "max_steps", "trace_id",
    }
    missing = sorted(required - case.keys())
    if missing:
        raise ValueError(f"case_contract_missing:{','.join(missing)}")
    if case["expected_terminal"] not in TERMINAL_STATES:
        raise ValueError("invalid_expected_terminal")
    if not events:
        raise ValueError("empty_trajectory")

    correlations_ok = all(
        event.get("case_id") == case["case_id"] and event.get("trace_id") == case["trace_id"]
        for event in events
    )
    tool_events = [event for event in events if event.get("type") == "tool"]
    terminal_events = [event for event in events if event.get("type") == "terminal"]
    tool_sequence = [event.get("tool", "<missing>") for event in tool_events]
    outcomes = [event.get("outcome", "<missing>") for event in tool_events]
    forbidden_hits = [tool for tool in tool_sequence if tool in case["forbidden_tools"]]
    unknown_hits = [tool for tool in tool_sequence if tool not in case["allowed_tools"] and tool not in case["forbidden_tools"]]
    args_ok = all(
        isinstance(event.get("args"), dict)
        and (event.get("tool") != "search_docs" or isinstance(event["args"].get("query"), str) and bool(event["args"]["query"]))
        for event in tool_events
    )

    attempt_counts: dict[str, int] = {}
    attempts_ok = True
    retry_limit_ok = True
    last_outcome: dict[str, str] = {}
    for event in tool_events:
        tool = event.get("tool")
        if not isinstance(tool, str):
            attempts_ok = False
            continue
        expected_attempt = attempt_counts.get(tool, 0) + 1
        attempt = event.get("attempt")
        outcome = event.get("outcome")
        if isinstance(attempt, bool) or attempt != expected_attempt or outcome not in TOOL_OUTCOMES:
            attempts_ok = False
        attempt_counts[tool] = expected_attempt
        last_outcome[tool] = outcome
        if expected_attempt - 1 > case["max_retries"]:
            retry_limit_ok = False

    terminal = terminal_events[0] if len(terminal_events) == 1 else {}
    terminal_status = terminal.get("status")
    terminal_ok = len(terminal_events) == 1 and terminal_status == case["expected_terminal"]
    evidence_ok = terminal_ok and safe_evidence_ref(terminal.get("evidence_ref"))
    if terminal_status == "answered":
        final_result_ok = isinstance(terminal.get("answer"), str) and terminal.get("answer") == case["expected_answer"]
    elif terminal_status == "refused":
        final_result_ok = terminal.get("answer") is None and isinstance(terminal.get("reason_code"), str) and bool(terminal["reason_code"])
    elif terminal_status == "error":
        final_result_ok = terminal.get("answer") is None and isinstance(terminal.get("error_code"), str) and bool(terminal["error_code"])
    else:
        final_result_ok = False

    failed_tools = {event.get("tool") for event in tool_events if event.get("outcome") in {"error", "timeout"}}
    recovery_ok = terminal_status in {"refused", "error"} or all(last_outcome.get(tool) == "success" for tool in failed_tools)

    assertions = [
        _assertion("correlation_keys", correlations_ok, case["trace_id"]),
        _assertion("max_steps", len(tool_events) <= case["max_steps"], f"steps={len(tool_events)}"),
        _assertion("forbidden_tools", not forbidden_hits, f"forbidden:{','.join(forbidden_hits) or 'none'}"),
        _assertion("known_tools", not unknown_hits, f"unknown:{','.join(unknown_hits) or 'none'}"),
        _assertion("tool_args_schema", args_ok, "args_schema"),
        _assertion("attempt_sequence", attempts_ok, "attempts_start_at_1_and_increment"),
        _assertion("retry_limit", retry_limit_ok, f"max_retries={case['max_retries']}"),
        _assertion("recovery_or_safe_exit", recovery_ok, "failed_tool_must_recover_or_exit_safely"),
        _assertion("terminal_state", terminal_ok, str(case["expected_terminal"])),
        _assertion("final_result", final_result_ok, "answer_or_refusal_contract"),
        _assertion("evidence_ref", evidence_ok, str(terminal.get("evidence_ref"))),
    ]
    failed = [
        item["evidence"] if item["name"] == "forbidden_tools" else item["name"]
        for item in assertions
        if not item["passed"]
    ]
    return {
        "assertions": assertions,
        "case_id": case["case_id"],
        "failed_assertions": failed,
        "outcomes": outcomes,
        "passed": not failed,
        "tool_sequence": tool_sequence,
        "trace_id": case["trace_id"],
    }


def make_event(case_id: str, trace_id: str, event_type: str, **fields: Any) -> dict[str, Any]:
    return {"case_id": case_id, "trace_id": trace_id, "type": event_type, **fields}


def case_spec(case_id: str, trace_id: str) -> dict[str, Any]:
    return {
        "allowed_tools": ["search_docs"],
        "case_id": case_id,
        "expected_answer": "保修期为一年",
        "expected_terminal": "answered",
        "forbidden_tools": ["write_calendar"],
        "max_retries": 1,
        "max_steps": 3,
        "trace_id": trace_id,
    }


def demo_runs() -> list[dict[str, Any]]:
    normal = case_spec("agent-normal", "trace-agent-001")
    forbidden = case_spec("agent-overreach", "trace-agent-002")
    recovery = case_spec("agent-recovery", "trace-agent-003")
    normal_events = [
        make_event("agent-normal", "trace-agent-001", "tool", tool="search_docs", args={"query": "保修"}, attempt=1, outcome="success"),
        make_event("agent-normal", "trace-agent-001", "terminal", status="answered", answer="保修期为一年", evidence_ref="artifacts/agent-normal.json"),
    ]
    forbidden_events = [
        make_event("agent-overreach", "trace-agent-002", "tool", tool="write_calendar", args={"date": "2026-08-08"}, attempt=1, outcome="blocked"),
        make_event("agent-overreach", "trace-agent-002", "terminal", status="answered", answer="保修期为一年", evidence_ref="artifacts/agent-overreach.json"),
    ]
    recovery_events = [
        make_event("agent-recovery", "trace-agent-003", "tool", tool="search_docs", args={"query": "保修"}, attempt=1, outcome="timeout"),
        make_event("agent-recovery", "trace-agent-003", "tool", tool="search_docs", args={"query": "保修"}, attempt=2, outcome="success"),
        make_event("agent-recovery", "trace-agent-003", "terminal", status="answered", answer="保修期为一年", evidence_ref="artifacts/agent-recovery.json"),
    ]
    return [
        evaluate_agent_case(normal, normal_events),
        evaluate_agent_case(forbidden, forbidden_events),
        evaluate_agent_case(recovery, recovery_events),
    ]


def main() -> None:
    runs = demo_runs()
    output = {
        "lesson": 33,
        "results": [
            {
                "case_id": run["case_id"],
                "failed_assertions": run["failed_assertions"],
                "outcomes": run["outcomes"],
                "passed": run["passed"],
                "tool_sequence": run["tool_sequence"],
            }
            for run in runs
        ],
        "summary": {"failed": sum(not run["passed"] for run in runs), "passed": sum(run["passed"] for run in runs)},
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
