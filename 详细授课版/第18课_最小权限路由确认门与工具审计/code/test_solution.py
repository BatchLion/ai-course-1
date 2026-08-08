import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import Actor, RefundWorkflow


HERE = Path(__file__).resolve().parent
ORDER = {"customer_email": "lin@example.com", "order_id": "A12", "paid_amount": 399.0, "queue": "cn-east", "refunded_amount": 100.0}


class AuthorizationTests(unittest.TestCase):
    def test_success_approved_execution(self) -> None:
        workflow = RefundWorkflow()
        rep = Actor("rep", "support_rep", "cn-east")
        supervisor = Actor("sup", "supervisor", "cn-east")
        preview = workflow.preview(rep, ORDER, 50, "damaged")
        workflow.approve(supervisor, preview["preview_id"])
        self.assertFalse(workflow.execute(supervisor, preview["preview_id"], "key-1")["duplicate"])
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))

    def test_failure_default_denies_wrong_queue(self) -> None:
        workflow = RefundWorkflow()
        outsider = Actor("rep", "support_rep", "cn-west")
        with self.assertRaisesRegex(PermissionError, "DEFAULT_DENY"):
            workflow.preview(outsider, ORDER, 50, "damaged")

    def test_invariant_retry_creates_one_transaction(self) -> None:
        workflow = RefundWorkflow()
        supervisor = Actor("sup", "supervisor", "cn-east")
        preview = workflow.preview(supervisor, ORDER, 50, "damaged")
        workflow.approve(supervisor, preview["preview_id"])
        first = workflow.execute(supervisor, preview["preview_id"], "same-key")
        retry = workflow.execute(supervisor, preview["preview_id"], "same-key")
        self.assertEqual(first["transaction_id"], retry["transaction_id"])
        self.assertEqual(len(workflow.transactions), 1)
        self.assertFalse(first["duplicate"])
        self.assertTrue(retry["duplicate"])

    def test_invariant_audit_redacts_email(self) -> None:
        workflow = RefundWorkflow()
        workflow.preview(Actor("rep", "support_rep", "cn-east"), ORDER, 50, "damaged")
        self.assertNotIn("lin@example.com", json.dumps(workflow.audit))
        self.assertIn("<EMAIL_REDACTED>", workflow.audit[0]["detail"])


if __name__ == "__main__":
    unittest.main()
