import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from solution import REFUND_RATE_SQL, create_fixture, open_read_only, query_refund_rate


HERE = Path(__file__).resolve().parent


class ReadOnlySqlBaselineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "analytics.sqlite"
        create_fixture(self.path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_success_refund_rate_counts_each_order_once(self) -> None:
        rows = query_refund_rate(self.path, "2026-07-01T00:00:00", "2026-08-01T00:00:00")
        self.assertEqual(
            rows,
            [
                {"city": "上海", "paid_orders": 2, "refund_rate": 0.5, "refunded_orders": 1},
                {"city": "北京", "paid_orders": 1, "refund_rate": 1.0, "refunded_orders": 1},
            ],
        )

    def test_half_open_interval_includes_last_second_but_excludes_end(self) -> None:
        rows = query_refund_rate(self.path, "2026-07-31T23:59:59", "2026-08-01T00:00:00")
        self.assertEqual(rows, [{"city": "上海", "paid_orders": 1, "refund_rate": 0.0, "refunded_orders": 0}])

    def test_parameters_cannot_become_sql(self) -> None:
        rows = query_refund_rate(self.path, "2026-07-01' OR 1=1 --", "2026-08-01T00:00:00")
        self.assertIsInstance(rows, list)
        self.assertEqual(REFUND_RATE_SQL.count("?"), 3)

    def test_read_only_connection_rejects_write(self) -> None:
        connection = open_read_only(self.path)
        try:
            with self.assertRaises(sqlite3.OperationalError):
                connection.execute("INSERT INTO orders VALUES ('X', 'X', '2026-07-01', 'paid')")
        finally:
            connection.close()

    def test_invalid_bounds_limit_and_budget_fail_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "INVALID_HALF_OPEN_INTERVAL"):
            query_refund_rate(self.path, "2026-08-01", "2026-07-01")
        with self.assertRaisesRegex(ValueError, "INVALID_LIMIT"):
            query_refund_rate(self.path, "2026-07-01", "2026-08-01", limit=101)
        with self.assertRaisesRegex(RuntimeError, "QUERY_BUDGET_EXCEEDED"):
            query_refund_rate(self.path, "2026-07-01", "2026-08-01", progress_budget=1)

    def test_query_contract_has_distinct_half_open_and_limit(self) -> None:
        normalized = " ".join(REFUND_RATE_SQL.upper().split())
        self.assertIn("SELECT DISTINCT ORDER_ID", normalized)
        self.assertIn("PAID_AT >= ? AND PAID_AT < ?", normalized)
        self.assertIn("LIMIT ?", normalized)

    def test_stdout_matches_expected(self) -> None:
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
