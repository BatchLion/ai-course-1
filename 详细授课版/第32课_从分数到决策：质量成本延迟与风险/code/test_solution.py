import math
import unittest

from solution import demo_candidates, dominates, pareto_analysis, validate_candidate


class ParetoDecisionTests(unittest.TestCase):
    def test_success_keeps_real_tradeoffs(self) -> None:
        analysis = pareto_analysis(demo_candidates())
        self.assertEqual(analysis["pareto"], ["balanced", "budget", "high_quality"])
        self.assertTrue(
            dominates(
                {"quality": 0.9, "cost": 1.0, "latency": 500, "risk": 0.1},
                {"quality": 0.8, "cost": 1.5, "latency": 600, "risk": 0.2},
            )
        )

    def test_failure_rejects_missing_or_non_finite_metrics(self) -> None:
        ok, reason = validate_candidate("missing", {"gates_passed": True, "metrics": {"quality": 1}})
        self.assertFalse(ok)
        self.assertIn("incomplete", reason)
        ok, reason = validate_candidate(
            "nan",
            {"gates_passed": True, "metrics": {"quality": math.nan, "cost": 1, "latency": 1, "risk": 0}},
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "invalid_metric:quality")

    def test_engineering_invariant_excludes_blocked_and_dominated(self) -> None:
        analysis = pareto_analysis(demo_candidates())
        self.assertNotIn("unsafe", analysis["pareto"])
        self.assertNotIn("missing_risk", analysis["pareto"])
        self.assertNotIn("dominated", analysis["pareto"])
        self.assertEqual(analysis["statuses"]["unsafe"], "blocked")
        self.assertEqual(analysis["statuses"]["dominated"], "dominated")


if __name__ == "__main__":
    unittest.main(verbosity=2)
