import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import LABELS, classification_metrics, confusion, demo_samples, route_actions, validate_samples


HERE = Path(__file__).resolve().parent


class MetricsTests(unittest.TestCase):
    def test_success_metrics_actions_and_stdout(self) -> None:
        samples = demo_samples()
        metrics = classification_metrics(samples)
        self.assertEqual(metrics["accuracy"], 0.8)
        self.assertEqual(route_actions(samples, {"refund": 0.7, "complaint": 0.55, "other": 0.65})["clarify"], 2)
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))

    def test_failure_rejects_invalid_probability_sum(self) -> None:
        bad = [{"id": "x", "true_label": "refund", "probabilities": {"refund": 0.8, "complaint": 0.3, "other": 0.1}}]
        with self.assertRaisesRegex(ValueError, "INVALID_PROBABILITY_DISTRIBUTION"):
            validate_samples(bad)

    def test_invariant_confusion_total_equals_sample_count(self) -> None:
        samples = demo_samples()
        matrix = confusion(samples)
        self.assertEqual(sum(matrix[truth][pred] for truth in LABELS for pred in LABELS), len(samples))
        self.assertEqual(sum(classification_metrics(samples)["per_class"][label]["support"] for label in LABELS), len(samples))

    def test_failure_requires_all_thresholds(self) -> None:
        with self.assertRaisesRegex(ValueError, "THRESHOLD_LABELS_MISMATCH"):
            route_actions(demo_samples(), {"refund": 0.7})


if __name__ == "__main__":
    unittest.main()
