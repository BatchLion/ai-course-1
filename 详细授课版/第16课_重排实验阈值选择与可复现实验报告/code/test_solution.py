import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import demo_rows, reciprocal_rank_fusion, regression_gate, validate_comparable


HERE = Path(__file__).resolve().parent


class ExperimentTests(unittest.TestCase):
    def test_success_gate_and_stdout_contract(self) -> None:
        result = regression_gate(demo_rows("baseline"), demo_rows("candidate"))
        self.assertTrue(result["passed"])
        completed = subprocess.run(
            [sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True
        )
        expected = json.loads((HERE / "expected_output.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(completed.stdout), expected)

    def test_failure_detects_frozen_data_drift(self) -> None:
        baseline = {"dataset_version": "v1", "index_version": "i1", "model": "m", "seed": 1, "test_ids": ["q1"]}
        candidate = {**baseline, "dataset_version": "v2"}
        with self.assertRaisesRegex(ValueError, "dataset_version"):
            validate_comparable(baseline, candidate)

    def test_invariant_rrf_contains_each_unique_id_once(self) -> None:
        fused = reciprocal_rank_fusion([["a", "b"], ["b", "c"]])
        self.assertEqual(len(fused), len(set(fused)))
        self.assertEqual(set(fused), {"a", "b", "c"})

    def test_failure_hard_slice_blocks_release(self) -> None:
        candidate = demo_rows("candidate")
        candidate[0]["citation_supported"] = False
        result = regression_gate(demo_rows("baseline"), candidate)
        self.assertFalse(result["passed"])
        self.assertIn("HIGH_RISK_CITATION_BELOW_GATE", result["reasons"])


if __name__ == "__main__":
    unittest.main()
