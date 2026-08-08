import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import MockTools, TraceStore, emit_event, replay_answer, replay_events, run_agent, validate_trace


HERE = Path(__file__).resolve().parent


class SafeTraceTests(unittest.TestCase):
    def test_success_checkpoint_and_replay(self) -> None:
        result = run_agent("回答退款期", MockTools())
        store = TraceStore()
        checkpoint_id = store.save(result["events"])
        replayed = replay_events(store, checkpoint_id)
        self.assertEqual(replay_answer(replayed), result["answer"])
        self.assertTrue(all(event["replay"] for event in replayed))
        self.assertEqual([e["ts_ms"] for e in replayed], [e["ts_ms"] for e in result["events"]])

    def test_failure_has_controlled_reason_code(self) -> None:
        result = run_agent("回答退款期", MockTools(fail_lookup=True))
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["events"][-1]["reason_code"], "TOOL_TIMEOUT")
        validate_trace(result["events"])

    def test_sensitive_goal_never_enters_trace_or_checkpoint(self) -> None:
        goal = "alice@example.com 13800138000 Bearer secret-123"
        result = run_agent(goal, MockTools())
        store = TraceStore()
        checkpoint_id = store.save(result["events"])
        serialized = json.dumps(store.load(checkpoint_id), ensure_ascii=False)
        for secret in ("alice@example.com", "13800138000", "secret-123"):
            self.assertNotIn(secret, serialized)

    def test_unknown_reason_and_unsafe_field_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "UNKNOWN_REASON_CODE"):
            emit_event([], run_id="r1", node="x", status="ok", reason_code="FREE_TEXT", details={})
        with self.assertRaisesRegex(ValueError, "UNSAFE_DETAIL_FIELDS"):
            emit_event([], run_id="r1", node="x", status="ok", reason_code="PLAN_READY", details={"raw_prompt": "secret"})

    def test_action_without_result_is_rejected(self) -> None:
        events = []
        emit_event(events, run_id="r1", node="lookup", status="started", reason_code="TOOL_STARTED", details={"action_id": "a1", "tool": "lookup_policy"})
        with self.assertRaisesRegex(ValueError, "ACTION_WITHOUT_RESULT"):
            validate_trace(events)

    def test_stdout_matches_expected(self) -> None:
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        expected = json.loads((HERE / "expected_output.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(completed.stdout), expected)


if __name__ == "__main__":
    unittest.main()
