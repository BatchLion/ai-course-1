import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import classifier_adapter, demo_runs, paired_compare, release_decision, validate_paired_runs


HERE = Path(__file__).resolve().parent
COSTS = {"baseline": {"monthly_cost": 1200.0, "p95_ms": 80.0}, "candidate": {"monthly_cost": 2200.0, "p95_ms": 180.0}}


class FairComparisonTests(unittest.TestCase):
    def test_success_paired_comparison_and_stdout(self) -> None:
        truth, baseline, candidate = demo_runs()
        self.assertEqual(paired_compare(baseline, candidate, truth), {"candidate_loss": 1, "candidate_win": 3, "tie": 4})
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))

    def test_failure_rejects_different_test_ids(self) -> None:
        _, baseline, candidate = demo_runs()
        candidate = copy.deepcopy(candidate)
        candidate["test_ids"] = candidate["test_ids"][:-1]
        with self.assertRaisesRegex(ValueError, "UNFAIR_COMPARISON"):
            validate_paired_runs(baseline, candidate)

    def test_invariant_hard_slice_prevents_full_adopt(self) -> None:
        truth, baseline, candidate = demo_runs()
        paired = paired_compare(baseline, candidate, truth)
        self.assertEqual(sum(paired.values()), len(truth))
        decision = release_decision(baseline, candidate, truth, COSTS)
        self.assertEqual(decision["decision"], "PILOT_POLICY_5_PERCENT")
        self.assertIn("COMPLAINT_RECALL_BELOW_GATE", decision["reasons"])
        self.assertEqual(decision["rollback_model"], "baseline-b01")

    def test_failure_adapter_rejects_invalid_probabilities(self) -> None:
        with self.assertRaisesRegex(ValueError, "INVALID_ADAPTER_PROBABILITIES"):
            classifier_adapter({"probabilities": {"policy": 0.9, "other": 0.9}}, "m", "t")


if __name__ == "__main__":
    unittest.main()
