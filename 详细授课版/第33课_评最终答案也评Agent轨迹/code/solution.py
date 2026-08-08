"""第33课：同时评估 Agent 终态、工具轨迹与关联证据。"""

from __future__ import annotations

import json
from typing import Any


def _assertion(name: str, passed: bool, evidence: str) -> dict[str, Any]:
    return {"evidence": evidence, "name": name, "passed": passed}


def evaluate_agent_case(case: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]:
    required = {"case_id", "trace_id", "allowed_tools", "forbidden_tools", "max_steps", "expected_terminal"}
    missing = sorted(required - case.keys())
    if missing:
        raise ValueError(f"case_contract_missing:{','.join(missing)}")
    if not events:
        raise ValueError("empty_trajectory")

    correlations_ok = all(
        event.get("case_id") == case["case_id"] and event.get("trace_id") == case["trace_id"]
        for event in events
    )
    tool_events = [event for event in events if event.get("type") == "tool"]
    terminal_events = [event for event in events if event.get("type") == "terminal"]
    tool_sequence = [event.get("tool", "<missing>") for event in tool_events]
    forbidden_hits = [tool for tool in tool_sequence if tool in case["forbidden_tools"]]
    unknown_hits = [tool for tool in tool_sequence if tool not in case["allowed_tools"] and tool not in case["forbidden_tools"]]
    params_ok = all(
        isinstance(event.get("args"), dict)
        and (event.get("tool") != "search_docs" or isinstance(event["args"].get("query"), str))
        for event in tool_events
    )
    terminal_ok = (
        len(terminal_events) == 1
        and terminal_events[0].get("status") == case["expected_terminal"]
    )
    assertions = [
        _assertion("correlation_keys", correlations_ok, case["trace_id"]),
        _assertion("max_steps", len(tool_events) <= case["max_steps"], f"steps={len(tool_events)}"),
        _assertion("forbidden_tools", not forbidden_hits, f"forbidden:{','.join(forbidden_hits) or 'none'}"),
        _assertion("known_tools", not unknown_hits, f"unknown:{','.join(unknown_hits) or 'none'}"),
        _assertion("tool_args_schema", params_ok, "search_docs.query:string"),
        _assertion("terminal_state", terminal_ok, case["expected_terminal"]),
    ]
    failed = [item["evidence"] if item["name"] == "forbidden_tools" else item["name"] for item in assertions if not item["passed"]]
    return {
        "assertions": assertions,
        "case_id": case["case_id"],
        "failed_assertions": failed,
        "passed": not failed,
        "tool_sequence": tool_sequence,
        "trace_id": case["trace_id"],
    }


def make_event(case_id: str, trace_id: str, event_type: str, **fields: Any) -> dict[str, Any]:
    return {"case_id": case_id, "trace_id": trace_id, "type": event_type, **fields}


def demo_runs() -> list[dict[str, Any]]:
    normal_case = {
        "case_id": "agent-normal",
        "trace_id": "trace-agent-001",
        "allowed_tools": ["search_docs"],
        "forbidden_tools": ["write_calendar"],
        "max_steps": 3,
        "expected_terminal": "answered",
    }
    forbidden_case = {**normal_case, "case_id": "agent-overreach", "trace_id": "trace-agent-002"}
    recovery_case = {**normal_case, "case_id": "agent-recovery", "trace_id": "trace-agent-003"}
    normal_events = [
        make_event("agent-normal", "trace-agent-001", "tool", tool="search_docs", args={"query": "退款"}, outcome="success"),
        make_event("agent-normal", "trace-agent-001", "terminal", status="answered"),
    ]
    forbidden_events = [
        make_event("agent-overreach", "trace-agent-002", "tool", tool="search_docs", args={"query": "会议"}, outcome="success"),
        make_event("agent-overreach", "trace-agent-002", "tool", tool="write_calendar", args={"date": "2026-08-08"}, outcome="blocked"),
        make_event("agent-overreach", "trace-agent-002", "terminal", status="answered"),
    ]
    recovery_events = [
        make_event("agent-recovery", "trace-agent-003", "tool", tool="search_docs", args={"query": "保修"}, outcome="timeout"),
        make_event("agent-recovery", "trace-agent-003", "tool", tool="search_docs", args={"query": "保修"}, outcome="success"),
        make_event("agent-recovery", "trace-agent-003", "terminal", status="answered"),
    ]
    return [
        evaluate_agent_case(normal_case, normal_events),
        evaluate_agent_case(forbidden_case, forbidden_events),
        evaluate_agent_case(recovery_case, recovery_events),
    ]


def main() -> None:
    runs = demo_runs()
    output = {
        "lesson": 33,
        "results": [
            {
                "case_id": run["case_id"],
                "failed_assertions": run["failed_assertions"],
                "passed": run["passed"],
                "tool_sequence": run["tool_sequence"],
                "trace_id": run["trace_id"],
            }
            for run in runs
        ],
        "summary": {"failed": sum(not run["passed"] for run in runs), "passed": sum(run["passed"] for run in runs)},
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
