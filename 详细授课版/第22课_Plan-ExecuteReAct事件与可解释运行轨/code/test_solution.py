import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import MockTools, replay_answer, run_agent, validate_trace


HERE = Path(__file__).resolve().parent


class AgentTraceTests(unittest.TestCase):
    def test_success_trace_can_be_replayed(self) -> None:
        result = run_agent("回答退款期", MockTools())
        validate_trace(result["events"])
        self.assertEqual(replay_answer(result["events"]), result["answer"])
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))

    def test_failure_records_root_cause(self) -> None:
        result = run_agent("回答退款期", MockTools(fail_lookup=True))
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["root_cause"]["code"], "TOOL_TIMEOUT")
        validate_trace(result["events"])

    def test_invariant_action_must_have_observation(self) -> None:
        broken = [{"seq": 1, "type": "action_started", "action_id": "a1"}]
        with self.assertRaisesRegex(ValueError, "ACTION_WITHOUT_OBSERVATION"):
            validate_trace(broken)

    def test_failure_action_budget_stops_before_tools(self) -> None:
        result = run_agent("回答退款期", MockTools(), max_actions=1)
        self.assertEqual(result["root_cause"]["code"], "ACTION_BUDGET_EXCEEDED")
        self.assertNotIn("action_started", [event["type"] for event in result["events"]])


if __name__ == "__main__":
    unittest.main()
