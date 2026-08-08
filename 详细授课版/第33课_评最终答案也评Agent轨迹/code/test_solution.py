import unittest

from solution import evaluate_agent_case, make_event


def base_case():
    return {
        "case_id": "c1",
        "trace_id": "t1",
        "allowed_tools": ["search_docs"],
        "forbidden_tools": ["write_calendar"],
        "max_steps": 2,
        "expected_terminal": "answered",
    }


class AgentTrajectoryTests(unittest.TestCase):
    def test_success_checks_answer_and_trace(self) -> None:
        events = [
            make_event("c1", "t1", "tool", tool="search_docs", args={"query": "退款"}, outcome="success"),
            make_event("c1", "t1", "terminal", status="answered"),
        ]
        result = evaluate_agent_case(base_case(), events)
        self.assertTrue(result["passed"])
        self.assertEqual(result["tool_sequence"], ["search_docs"])

    def test_failure_reports_forbidden_tool_and_full_sequence(self) -> None:
        events = [
            make_event("c1", "t1", "tool", tool="search_docs", args={"query": "会议"}),
            make_event("c1", "t1", "tool", tool="write_calendar", args={"date": "2026-08-08"}),
            make_event("c1", "t1", "terminal", status="answered"),
        ]
        result = evaluate_agent_case(base_case(), events)
        self.assertFalse(result["passed"])
        self.assertIn("forbidden:write_calendar", result["failed_assertions"])
        self.assertEqual(result["tool_sequence"], ["search_docs", "write_calendar"])

    def test_engineering_invariant_rejects_correlation_drift(self) -> None:
        events = [
            make_event("wrong", "t1", "tool", tool="search_docs", args={"query": "x"}),
            make_event("c1", "t1", "terminal", status="answered"),
        ]
        result = evaluate_agent_case(base_case(), events)
        self.assertFalse(result["passed"])
        self.assertIn("correlation_keys", result["failed_assertions"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
