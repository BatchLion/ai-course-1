import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import classify, initial_state, retrieve, run_graph


HERE = Path(__file__).resolve().parent


class StateGraphTests(unittest.TestCase):
    def test_success_reaches_closed_and_stdout(self) -> None:
        final = run_graph(initial_state("T1", "退款期政策是什么？"))
        self.assertEqual(final["status"], "closed")
        self.assertIn("policy-refund-cn-v3", final["draft"])
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))

    def test_failure_rejects_invalid_transition(self) -> None:
        with self.assertRaisesRegex(ValueError, "INVALID_TRANSITION"):
            retrieve(initial_state("T1", "hello"))

    def test_invariant_completed_node_is_idempotent(self) -> None:
        once = classify(initial_state("T1", "退款政策"))
        twice = classify(once)
        self.assertEqual(once, twice)
        self.assertEqual(len(twice["events"]), 1)

    def test_failure_enforces_step_budget(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "STEP_BUDGET_EXCEEDED"):
            run_graph(initial_state("T1", "退款政策"), max_steps=2)


if __name__ == "__main__":
    unittest.main()
