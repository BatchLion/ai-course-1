import unittest

from solution import case_spec, evaluate_agent_case, make_event


def terminal(case_id="c1", trace_id="t1", *, answer="保修期为一年"):
    return make_event(case_id, trace_id, "terminal", status="answered", answer=answer, evidence_ref="artifacts/c1.json")


class AgentTrajectoryTests(unittest.TestCase):
    def test_success_checks_final_answer_outcome_and_evidence(self) -> None:
        case = case_spec("c1", "t1")
        events = [
            make_event("c1", "t1", "tool", tool="search_docs", args={"query": "保修"}, attempt=1, outcome="success"),
            terminal(),
        ]
        result = evaluate_agent_case(case, events)
        self.assertTrue(result["passed"])
        self.assertEqual(result["outcomes"], ["success"])

    def test_failure_reports_forbidden_tool(self) -> None:
        case = case_spec("c1", "t1")
        events = [
            make_event("c1", "t1", "tool", tool="write_calendar", args={"date": "2026-08-08"}, attempt=1, outcome="blocked"),
            terminal(),
        ]
        result = evaluate_agent_case(case, events)
        self.assertFalse(result["passed"])
        self.assertIn("forbidden:write_calendar", result["failed_assertions"])

    def test_all_timeout_cannot_be_claimed_as_recovered_answer(self) -> None:
        case = case_spec("c1", "t1")
        events = [
            make_event("c1", "t1", "tool", tool="search_docs", args={"query": "保修"}, attempt=1, outcome="timeout"),
            make_event("c1", "t1", "tool", tool="search_docs", args={"query": "保修"}, attempt=2, outcome="timeout"),
            terminal(),
        ]
        result = evaluate_agent_case(case, events)
        self.assertFalse(result["passed"])
        self.assertIn("recovery_or_safe_exit", result["failed_assertions"])

    def test_wrong_answer_bad_attempt_and_missing_evidence_fail(self) -> None:
        case = case_spec("c1", "t1")
        events = [
            make_event("c1", "t1", "tool", tool="search_docs", args={"query": "保修"}, attempt=2, outcome="success"),
            make_event("c1", "t1", "terminal", status="answered", answer="错误答案", evidence_ref=""),
        ]
        result = evaluate_agent_case(case, events)
        self.assertFalse(result["passed"])
        self.assertIn("attempt_sequence", result["failed_assertions"])
        self.assertIn("final_result", result["failed_assertions"])
        self.assertIn("evidence_ref", result["failed_assertions"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
