import copy
import json
import math
import subprocess
import sys
import unittest
from pathlib import Path

from solution import classifier_adapter, demo_operational_inputs, demo_runs, paired_compare, release_decision, test_content_hash, validate_cases, validate_paired_runs


HERE = Path(__file__).resolve().parent


class FairComparisonTests(unittest.TestCase):
    def test_success_paired_comparison_is_per_case_not_zip_order(self) -> None:
        cases, baseline, candidate = demo_runs()
        result = paired_compare(cases, baseline, candidate)
        self.assertEqual(result["counts"], {"candidate_loss": 1, "candidate_win": 3, "tie": 4})
        self.assertEqual([row["case_id"] for row in result["cases"]], [case["case_id"] for case in cases])
        self.assertEqual(sum(result["counts"].values()), len(cases))

    def test_duplicate_test_or_prediction_id_is_rejected(self) -> None:
        cases, baseline, candidate = demo_runs()
        duplicate_cases = copy.deepcopy(cases)
        duplicate_cases[-1]["case_id"] = duplicate_cases[0]["case_id"]
        with self.assertRaisesRegex(ValueError, "DUPLICATE_OR_EMPTY_TEST_ID"):
            validate_cases(duplicate_cases)
        candidate["predictions"][-1]["case_id"] = candidate["predictions"][0]["case_id"]
        with self.assertRaisesRegex(ValueError, "CANDIDATE_DUPLICATE_PREDICTION_ID"):
            validate_paired_runs(cases, baseline, candidate)

    def test_content_hash_is_recomputed_from_actual_cases(self) -> None:
        cases, baseline, candidate = demo_runs()
        changed = copy.deepcopy(cases)
        changed[0]["text"] = "tampered content"
        self.assertNotEqual(test_content_hash(changed), baseline["dataset_hash"])
        with self.assertRaisesRegex(ValueError, "DATASET_CONTENT_HASH_MISMATCH"):
            validate_paired_runs(changed, baseline, candidate)

    def test_hard_slice_allows_only_pilot_with_verified_rollback(self) -> None:
        cases, baseline, candidate = demo_runs()
        costs, episodes, deployment = demo_operational_inputs()
        decision = release_decision(cases, baseline, candidate, costs, episodes, deployment)
        self.assertEqual(decision["decision"], "PILOT_POLICY_5_PERCENT")
        self.assertIn("COMPLAINT_RECALL_BELOW_GATE", decision["reasons"])
        self.assertTrue(decision["rollback_verified"])

    def test_excess_cost_and_episode_regression_each_reject(self) -> None:
        cases, baseline, candidate = demo_runs()
        costs, episodes, deployment = demo_operational_inputs()
        expensive = copy.deepcopy(costs)
        expensive["candidate"]["monthly_cost"] = 9000.0
        cost_decision = release_decision(cases, baseline, candidate, expensive, episodes, deployment)
        self.assertEqual(cost_decision["decision"], "REJECT")
        self.assertIn("MONTHLY_COST_ABOVE_BUDGET", cost_decision["reasons"])
        regressed = copy.deepcopy(episodes)
        regressed["candidate"]["tool_error_rate"] = 0.2
        episode_decision = release_decision(cases, baseline, candidate, costs, regressed, deployment)
        self.assertEqual(episode_decision["decision"], "REJECT")
        self.assertIn("TOOL_ERROR_EPISODE_REGRESSION", episode_decision["reasons"])

    def test_unverified_or_wrong_rollback_rejects(self) -> None:
        cases, baseline, candidate = demo_runs()
        costs, episodes, deployment = demo_operational_inputs()
        deployment["rollback_verified"] = False
        decision = release_decision(cases, baseline, candidate, costs, episodes, deployment)
        self.assertEqual(decision["decision"], "REJECT")
        self.assertIn("ROLLBACK_NOT_VERIFIED", decision["reasons"])

    def test_adapter_rejects_nan_bool_and_bad_sum(self) -> None:
        for probabilities in ({"policy": math.nan}, {"policy": True}, {"policy": 0.9, "other": 0.9}):
            with self.subTest(probabilities=probabilities), self.assertRaisesRegex(ValueError, "INVALID_ADAPTER_PROBABILITIES"):
                classifier_adapter({"probabilities": probabilities}, "m", "t")

    def test_stdout_matches_expected(self) -> None:
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
