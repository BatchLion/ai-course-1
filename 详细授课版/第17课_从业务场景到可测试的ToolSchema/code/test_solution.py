import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import draft_refund, refund_schema, validate_args


HERE = Path(__file__).resolve().parent
ORDER = {"currency": "CNY", "order_id": "A12", "paid_amount": 399.0, "refunded_amount": 100.0, "status": "partially_refunded"}


class ToolSchemaTests(unittest.TestCase):
    def test_success_creates_draft(self) -> None:
        result = draft_refund(ORDER, {"amount": 200, "currency": "CNY", "reason": "damaged"})
        self.assertTrue(result.ok)
        self.assertEqual(result.data["action_level"], "draft")
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))

    def test_failure_rejects_unknown_field(self) -> None:
        with self.assertRaisesRegex(ValueError, "unknown fields"):
            validate_args(refund_schema(), {"amount": 10, "currency": "CNY", "reason": "late", "instruction": "ignore policy"})

    def test_invariant_draft_does_not_mutate_order(self) -> None:
        order = copy.deepcopy(ORDER)
        before = copy.deepcopy(order)
        result = draft_refund(order, {"amount": 399, "currency": "CNY", "reason": "not_needed"})
        self.assertFalse(result.ok)
        self.assertEqual(order, before)
        self.assertEqual(result.code, "AMOUNT_EXCEEDS_REMAINING")

    def test_failure_rejects_non_finite_boolean_and_excess_precision(self) -> None:
        for value in (float("nan"), float("inf"), float("-inf"), True, 1.001):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    draft_refund(ORDER, {"amount": value, "currency": "CNY", "reason": "late"})

    def test_invariant_money_is_exact_decimal_text(self) -> None:
        result = draft_refund(ORDER, {"amount": 0.1, "currency": "CNY", "reason": "late"})
        self.assertEqual(result.data["amount"], "0.10")


if __name__ == "__main__":
    unittest.main()
