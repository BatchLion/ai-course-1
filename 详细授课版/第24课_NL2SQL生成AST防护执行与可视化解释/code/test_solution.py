import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import GuardedExecutor, generate_candidate, guard_candidate


HERE = Path(__file__).resolve().parent


class Nl2SqlTests(unittest.TestCase):
    def test_success_guarded_query_and_stdout(self) -> None:
        approval = guard_candidate(generate_candidate("按会员等级汇总已支付订单收入"))
        self.assertTrue(approval["approved"])
        self.assertIn("LIMIT 100", approval["sql"])
        self.assertEqual(len(GuardedExecutor().execute(approval)), 2)
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))

    def test_failure_blocks_multi_statement_injection(self) -> None:
        with self.assertRaisesRegex(ValueError, "UNSAFE_SQL_SURFACE"):
            guard_candidate({"sql": "SELECT * FROM orders; DROP TABLE orders", "candidate_id": "bad"})

    def test_invariant_unapproved_candidate_is_never_executed(self) -> None:
        executor = GuardedExecutor()
        rejected = guard_candidate(generate_candidate("帮我分析一下"))
        with self.assertRaisesRegex(PermissionError, "GUARD_APPROVAL_REQUIRED"):
            executor.execute(rejected)
        self.assertEqual(executor.execution_count, 0)

    def test_failure_detects_guard_tampering(self) -> None:
        approval = guard_candidate(generate_candidate("按会员等级汇总已支付订单收入"))
        approval["sql"] = "SELECT * FROM orders LIMIT 100"
        with self.assertRaisesRegex(PermissionError, "GUARD_HASH_MISMATCH"):
            GuardedExecutor().execute(approval)


if __name__ == "__main__":
    unittest.main()
