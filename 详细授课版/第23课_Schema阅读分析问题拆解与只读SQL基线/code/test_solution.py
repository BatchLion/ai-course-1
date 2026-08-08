import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import ReadOnlyDatabase, metric_query, validate_read_only_sql


HERE = Path(__file__).resolve().parent


class ReadOnlySqlTests(unittest.TestCase):
    def test_success_join_aggregation_and_stdout(self) -> None:
        rows = ReadOnlyDatabase().execute(metric_query())
        self.assertEqual(rows, [
            {"tier": "gold", "order_count": 2, "paid_revenue": 150.0},
            {"tier": "standard", "order_count": 1, "paid_revenue": 0.0},
        ])
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))

    def test_failure_rejects_update(self) -> None:
        with self.assertRaisesRegex(ValueError, "READ_ONLY_SELECT_REQUIRED|FORBIDDEN"):
            validate_read_only_sql("UPDATE orders SET amount = 0")

    def test_invariant_select_does_not_change_database(self) -> None:
        database = ReadOnlyDatabase()
        before = database.connection.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        database.execute(metric_query())
        after = database.connection.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        self.assertEqual(before, after)

    def test_failure_rejects_unknown_table(self) -> None:
        with self.assertRaisesRegex(ValueError, "TABLE_NOT_ALLOWED"):
            validate_read_only_sql("SELECT * FROM secrets")


if __name__ == "__main__":
    unittest.main()
