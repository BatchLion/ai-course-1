import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import KeywordBaseline, demo_data, group_split, validate_dataset


HERE = Path(__file__).resolve().parent


class DataPipelineTests(unittest.TestCase):
    def test_success_baseline_and_stdout(self) -> None:
        _, clean = demo_data()
        split = group_split(clean)
        model = KeywordBaseline()
        model.fit(split["train"])
        self.assertIn(model.predict("refund request"), {"refund", "complaint", "policy"})
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))

    def test_failure_rejects_conflicting_labels(self) -> None:
        records = [
            {"id": "a", "group_id": "g1", "label": "refund", "text": "same text"},
            {"id": "b", "group_id": "g2", "label": "complaint", "text": " same   text "},
        ]
        with self.assertRaisesRegex(ValueError, "CONFLICTING_LABELS"):
            validate_dataset(records)

    def test_invariant_groups_never_cross_splits(self) -> None:
        _, clean = demo_data()
        first = group_split(clean, seed=17)
        second = group_split(clean, seed=17)
        self.assertEqual(first, second)
        group_sets = [{row["group_id"] for row in first[name]} for name in ("train", "valid", "test")]
        self.assertFalse(group_sets[0] & group_sets[1])
        self.assertFalse(group_sets[0] & group_sets[2])
        self.assertFalse(group_sets[1] & group_sets[2])

    def test_failure_predict_before_fit(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "MODEL_NOT_FITTED"):
            KeywordBaseline().predict("refund")


if __name__ == "__main__":
    unittest.main()
