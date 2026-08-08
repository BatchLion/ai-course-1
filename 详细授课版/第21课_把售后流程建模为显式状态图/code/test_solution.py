import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import CheckpointStore, MockTools, initial_state, run_graph


HERE = Path(__file__).resolve().parent


class RecoverableGraphTests(unittest.TestCase):
    def test_success_checkpoint_resume_retry_and_stdout(self) -> None:
        store = CheckpointStore()
        tools = MockTools(failures_before_success=1)
        pending = run_graph(initial_state("T1", "申请退款"), store, tools)
        self.assertEqual(pending["status"], "waiting_approval")
        restored = store.load(pending["checkpoint_id"])
        final = run_graph(restored, store, tools, approval_decision="approved")
        self.assertEqual(final["status"], "closed")
        self.assertEqual(final["retry_count"], 1)
        self.assertEqual(tools.refund_count, 1)
        completed = subprocess.run(
            [sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True
        )
        self.assertEqual(
            json.loads(completed.stdout),
            json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")),
        )

    def test_failure_unknown_route_goes_human_review(self) -> None:
        result = run_graph(initial_state("T2", "随便聊聊"), CheckpointStore(), MockTools())
        self.assertEqual(result["status"], "human_review")
        self.assertEqual(result["events"][-1]["reason"], "NO_SAFE_ROUTE")

    def test_failure_retry_budget_goes_human_review(self) -> None:
        result = run_graph(
            initial_state("T3", "退款政策", max_retries=1),
            CheckpointStore(),
            MockTools(failures_before_success=99),
        )
        self.assertEqual(result["status"], "human_review")
        self.assertEqual(result["retry_count"], 2)
        self.assertEqual(result["events"][-1]["reason"], "RETRY_BUDGET_EXHAUSTED")

    def test_invariant_pending_approval_has_no_side_effect(self) -> None:
        tools = MockTools()
        result = run_graph(initial_state("T4", "申请退款"), CheckpointStore(), tools)
        self.assertEqual(result["approval_status"], "pending")
        self.assertEqual(tools.refund_count, 0)

    def test_invariant_same_checkpoint_replay_executes_once(self) -> None:
        store = CheckpointStore()
        tools = MockTools()
        pending = run_graph(initial_state("T5", "申请退款"), store, tools)
        checkpoint_id = pending["checkpoint_id"]
        first = run_graph(store.load(checkpoint_id), store, tools, approval_decision="approved")
        second = run_graph(store.load(checkpoint_id), store, tools, approval_decision="approved")
        self.assertEqual(first["side_effect_id"], second["side_effect_id"])
        self.assertEqual(tools.refund_count, 1)
        self.assertEqual(second["events"][-1]["reason"], "IDEMPOTENT_REPLAY")

    def test_failure_rejected_approval_stops_safely(self) -> None:
        store = CheckpointStore()
        tools = MockTools()
        pending = run_graph(initial_state("T6", "申请退款"), store, tools)
        result = run_graph(pending, store, tools, approval_decision="rejected")
        self.assertEqual(result["status"], "human_review")
        self.assertEqual(tools.refund_count, 0)


if __name__ == "__main__":
    unittest.main()
