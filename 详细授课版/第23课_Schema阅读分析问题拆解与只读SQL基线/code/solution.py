"""第23课：从指标口径到参数化、只读、有限结果集的 SQL 基线。"""

from __future__ import annotations

import json
import sqlite3
import tempfile
from pathlib import Path


REFUND_RATE_SQL = """
WITH refund_orders AS (
    SELECT DISTINCT order_id
    FROM refunds
    WHERE status = 'succeeded'
), scoped_orders AS (
    SELECT order_id, city
    FROM orders
    WHERE paid_at >= ? AND paid_at < ? AND status = 'paid'
)
SELECT
    o.city,
    COUNT(*) AS paid_orders,
    SUM(CASE WHEN r.order_id IS NOT NULL THEN 1 ELSE 0 END) AS refunded_orders,
    ROUND(1.0 * SUM(CASE WHEN r.order_id IS NOT NULL THEN 1 ELSE 0 END) / COUNT(*), 4) AS refund_rate
FROM scoped_orders AS o
LEFT JOIN refund_orders AS r ON r.order_id = o.order_id
GROUP BY o.city
ORDER BY o.city
LIMIT ?
""".strip()


def create_fixture(path: Path) -> None:
    connection = sqlite3.connect(path)
    try:
        connection.executescript(
            """
            CREATE TABLE orders (
                order_id TEXT PRIMARY KEY,
                city TEXT NOT NULL,
                paid_at TEXT NOT NULL,
                status TEXT NOT NULL
            );
            CREATE TABLE refunds (
                refund_id TEXT PRIMARY KEY,
                order_id TEXT NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(order_id)
            );
            """
        )
        connection.executemany(
            "INSERT INTO orders VALUES (?, ?, ?, ?)",
            [
                ("O1", "上海", "2026-07-01T00:00:00", "paid"),
                ("O2", "上海", "2026-07-31T23:59:59", "paid"),
                ("O3", "北京", "2026-08-01T00:00:00", "paid"),
                ("O4", "北京", "2026-07-15T12:00:00", "paid"),
                ("O5", "深圳", "2026-06-30T23:59:59", "paid"),
                ("O6", "上海", "2026-07-20T10:00:00", "cancelled"),
            ],
        )
        connection.executemany(
            "INSERT INTO refunds VALUES (?, ?, ?)",
            [
                ("R1", "O1", "succeeded"),
                ("R2", "O1", "succeeded"),
                ("R3", "O2", "failed"),
                ("R4", "O3", "succeeded"),
                ("R5", "O4", "succeeded"),
            ],
        )
        connection.commit()
    finally:
        connection.close()


def open_read_only(path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    connection.execute("PRAGMA query_only = ON")
    return connection


def query_refund_rate(
    path: Path,
    start_inclusive: str,
    end_exclusive: str,
    *,
    limit: int = 20,
    progress_budget: int = 20_000,
) -> list[dict[str, object]]:
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 100:
        raise ValueError("INVALID_LIMIT")
    if not isinstance(progress_budget, int) or isinstance(progress_budget, bool) or progress_budget < 1:
        raise ValueError("INVALID_PROGRESS_BUDGET")
    if start_inclusive >= end_exclusive:
        raise ValueError("INVALID_HALF_OPEN_INTERVAL")

    connection = open_read_only(path)
    steps = 0

    def progress() -> int:
        nonlocal steps
        steps += 1
        return int(steps > progress_budget)

    connection.set_progress_handler(progress, 1)
    try:
        cursor = connection.execute(REFUND_RATE_SQL, (start_inclusive, end_exclusive, limit))
        rows = cursor.fetchall()
    except sqlite3.OperationalError as error:
        if "interrupted" in str(error).lower():
            raise RuntimeError("QUERY_BUDGET_EXCEEDED") from error
        raise
    finally:
        connection.close()
    return [
        {"city": city, "paid_orders": paid, "refund_rate": rate, "refunded_orders": refunded}
        for city, paid, refunded, rate in rows
    ]


def run_demo() -> dict[str, object]:
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "analytics.sqlite"
        create_fixture(path)
        rows = query_refund_rate(path, "2026-07-01T00:00:00", "2026-08-01T00:00:00")
        connection = open_read_only(path)
        try:
            query_only = bool(connection.execute("PRAGMA query_only").fetchone()[0])
        finally:
            connection.close()
    return {
        "interval": {"end_exclusive": "2026-08-01T00:00:00", "start_inclusive": "2026-07-01T00:00:00"},
        "query_only": query_only,
        "refund_definition": "distinct order with at least one succeeded refund / paid orders",
        "rows": rows,
        "sql_has_limit": "LIMIT ?" in REFUND_RATE_SQL,
        "uses_bound_parameters": REFUND_RATE_SQL.count("?") == 3,
    }


def main() -> None:
    print(json.dumps(run_demo(), ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
