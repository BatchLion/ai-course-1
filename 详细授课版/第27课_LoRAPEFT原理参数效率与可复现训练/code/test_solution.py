import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import lora_forward, parameter_counts, validate_config


HERE = Path(__file__).resolve().parent


class LoraToyTests(unittest.TestCase):
    def test_success_low_rank_forward_and_stdout(self) -> None:
        base = [[1, 0], [0, 1]]
        output = lora_forward(base, [[0.5, 0.5]], [[1], [-1]], [2, 0], alpha=1)
        self.assertEqual(output, [3.0, -1.0])
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))

    def test_failure_rejects_unknown_target_module(self) -> None:
        config = {"alpha": 2, "base_model_id": "m", "base_revision": "r", "dropout": 0.1, "rank": 1, "target_modules": ["bad"]}
        with self.assertRaisesRegex(ValueError, "TARGET_MODULE_NOT_FOUND"):
            validate_config(config, {"q_proj"})

    def test_invariant_base_weights_remain_frozen(self) -> None:
        base = [[1, 0], [0, 1]]
        before = copy.deepcopy(base)
        lora_forward(base, [[0.5, 0.5]], [[1], [-1]], [2, 0], alpha=1)
        self.assertEqual(base, before)
        counts = parameter_counts([[1, 0, 0], [0, 1, 0]], rank=1)
        self.assertEqual(counts["adapter"], 5)
        self.assertEqual(counts["base"], 6)

    def test_failure_rejects_shape_mismatch(self) -> None:
        with self.assertRaisesRegex(ValueError, "INVALID_B_SHAPE"):
            lora_forward([[1, 0]], [[1, 0]], [[1, 2]], [1, 1], alpha=1)


if __name__ == "__main__":
    unittest.main()
