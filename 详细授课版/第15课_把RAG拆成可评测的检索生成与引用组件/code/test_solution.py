import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import EvalCase, build_demo, evaluate_dataset, score_case


HERE = Path(__file__).resolve().parent


class RagEvaluationTests(unittest.TestCase):
    def test_success_metrics_and_stdout_contract(self) -> None:
        result = evaluate_dataset(build_demo(), k=3)
        self.assertEqual(result["case_scores"][0]["rr"], 0.5)
        self.assertEqual(result["mrr"], 0.416667)
        completed = subprocess.run(
            [sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True
        )
        expected = json.loads((HERE / "expected_output.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(completed.stdout), expected)

    def test_failure_rejects_duplicate_ranking(self) -> None:
        case = EvalCase("bad", ("c1",), ("c1", "c1"), True, False, (True,))
        with self.assertRaisesRegex(ValueError, "duplicates"):
            score_case(case, 2)

    def test_invariant_mrr_is_mean_of_per_question_rr(self) -> None:
        result = evaluate_dataset(build_demo(), k=3)
        rrs = [row["rr"] for row in result["case_scores"] if row["rr"] is not None]
        self.assertAlmostEqual(result["mrr"], sum(rrs) / len(rrs), delta=0.000001)
        self.assertNotEqual(result["mrr"], result["case_scores"][0]["rr"])


if __name__ == "__main__":
    unittest.main()
