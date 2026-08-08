import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from solution import create_fixture, execute_prepared, prepare_query, validate_select_sql


HERE = Path(__file__).resolve().parent


class GuardedTemplateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "warehouse.sqlite"
        create_fixture(self.path)
        self.prepared = prepare_query({"parameters": {"status": "paid"}, "template_id": "paid_revenue_by_tier"})

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_success_uses_bound_template(self) -> None:
        self.assertEqual(
            execute_prepared(self.path, self.prepared),
            [
                {"customer_tier": "gold", "paid_orders": 2, "paid_revenue": 300.0},
                {"customer_tier": "silver", "paid_orders": 1, "paid_revenue": 50.0},
            ],
        )

    def test_rejects_star_unknown_column_function_and_table(self) -> None:
        attacks = [
            ("SELECT * FROM orders LIMIT 10", "SELECT_STAR_REJECTED"),
            ("SELECT o.secret FROM orders AS o LIMIT 10", "COLUMN_NOT_ALLOWED"),
            ("SELECT randomblob(10) FROM orders LIMIT 10", "FUNCTION_NOT_ALLOWED"),
            ("SELECT x.value FROM secrets AS x LIMIT 10", "TABLE_NOT_ALLOWED"),
        ]
        for sql, error in attacks:
            with self.subTest(sql=sql), self.assertRaisesRegex(ValueError, error):
                validate_select_sql(sql)

    def test_rejects_cartesian_excess_join_and_multistatement(self) -> None:
        attacks = [
            ("SELECT o.order_id FROM orders o, customers c LIMIT 10", "CARTESIAN_JOIN_REJECTED"),
            ("SELECT o.order_id FROM orders o JOIN customers c ON c.customer_id=o.customer_id JOIN orders x ON x.order_id=o.order_id LIMIT 10", "TOO_MANY_JOINS"),
            ("SELECT o.order_id FROM orders o LIMIT 10; DROP TABLE orders", "SQL_DELIMITER_OR_COMMENT_REJECTED"),
        ]
        for sql, error in attacks:
            with self.subTest(sql=sql), self.assertRaisesRegex(ValueError, error):
                validate_select_sql(sql)

    def test_candidate_schema_and_provenance_fail_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "TEMPLATE_NOT_ALLOWED"):
            prepare_query({"parameters": {}, "template_id": "model_supplied_sql"})
        with self.assertRaisesRegex(ValueError, "PARAMETER_SCHEMA_MISMATCH"):
            prepare_query({"parameters": {"status": "paid", "extra": "x"}, "template_id": "paid_revenue_by_tier"})
        tampered = dict(self.prepared)
        tampered["template_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "TEMPLATE_PROVENANCE_MISMATCH"):
            execute_prepared(self.path, tampered)

    def test_progress_budget_interrupts_expensive_execution(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "QUERY_BUDGET_EXCEEDED"):
            execute_prepared(self.path, self.prepared, progress_budget=1)

    def test_safe_limit_required(self) -> None:
        with self.assertRaisesRegex(ValueError, "SAFE_LIMIT_REQUIRED"):
            validate_select_sql("SELECT o.order_id FROM orders AS o")
        with self.assertRaisesRegex(ValueError, "SAFE_LIMIT_REQUIRED"):
            validate_select_sql("SELECT o.order_id FROM orders AS o LIMIT 1000")

    def test_stdout_matches_expected(self) -> None:
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
