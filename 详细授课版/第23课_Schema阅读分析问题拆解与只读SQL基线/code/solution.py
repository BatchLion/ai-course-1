"""第23课：Schema 粒度、JOIN/NULL 语义与双层只读 SQL 防线。"""

from __future__ import annotations

import json
import re
import sqlite3


ALLOWED_TABLES = {"customers", "orders"}
FORBIDDEN = {"alter", "attach", "create", "delete", "detach", "drop", "insert", "pragma", "replace", "update", "vacuum"}


def validate_read_only_sql(sql: str, allowed_tables: set[str] = ALLOWED_TABLES) -> list[str]:
    if "--" in sql or "/*" in sql:
        raise ValueError("SQL_COMMENTS_NOT_ALLOWED")
    statements = [part.strip() for part in sql.split(";") if part.strip()]
    if len(statements) != 1:
        raise ValueError("EXACTLY_ONE_STATEMENT_REQUIRED")
    normalized = statements[0]
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", normalized.lower())
    if not tokens or tokens[0] not in {"select", "with"}:
        raise ValueError("READ_ONLY_SELECT_REQUIRED")
    blocked = sorted(FORBIDDEN.intersection(tokens))
    if blocked:
        raise ValueError(f"FORBIDDEN_SQL_TOKEN:{blocked[0]}")
    tables = re.findall(r"\b(?:from|join)\s+([A-Za-z_][A-Za-z0-9_]*)", normalized, flags=re.IGNORECASE)
    unknown = sorted(set(name.lower() for name in tables) - allowed_tables)
    if unknown:
        raise ValueError(f"TABLE_NOT_ALLOWED:{unknown[0]}")
    if not tables:
        raise ValueError("QUERY_MUST_REFERENCE_ALLOWED_TABLE")
    return sorted(set(name.lower() for name in tables))


class ReadOnlyDatabase:
    def __init__(self) -> None:
        self.connection = sqlite3.connect(":memory:")
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript(
            """
            CREATE TABLE customers(customer_id TEXT PRIMARY KEY, tier TEXT NOT NULL);
            CREATE TABLE orders(order_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL,
                                amount REAL, status TEXT NOT NULL,
                                FOREIGN KEY(customer_id) REFERENCES customers(customer_id));
            INSERT INTO customers VALUES ('C1', 'gold'), ('C2', 'standard'), ('C3', 'standard');
            INSERT INTO orders VALUES
                ('O1', 'C1', 100.0, 'paid'),
                ('O2', 'C1', 50.0, 'paid'),
                ('O3', 'C2', 80.0, 'cancelled');
            """
        )
        self.connection.execute("PRAGMA query_only = ON")

    def execute(self, sql: str, params: tuple[object, ...] = ()) -> list[dict[str, object]]:
        validate_read_only_sql(sql)
        before = self.connection.total_changes
        steps = 0

        def progress() -> int:
            nonlocal steps
            steps += 1
            return 1 if steps > 10_000 else 0

        self.connection.set_progress_handler(progress, 100)
        try:
            rows = [dict(row) for row in self.connection.execute(sql, params).fetchall()]
        except sqlite3.OperationalError as error:
            if "interrupted" in str(error).lower():
                raise RuntimeError("QUERY_BUDGET_EXCEEDED") from error
            raise
        finally:
            self.connection.set_progress_handler(None, 0)
        if self.connection.total_changes != before:
            raise AssertionError("read-only execution changed the database")
        return rows


def metric_query() -> str:
    return """
        SELECT c.tier,
               COUNT(o.order_id) AS order_count,
               ROUND(COALESCE(SUM(CASE WHEN o.status = 'paid' THEN o.amount END), 0), 2) AS paid_revenue
        FROM customers AS c
        LEFT JOIN orders AS o ON o.customer_id = c.customer_id
        GROUP BY c.tier
        ORDER BY c.tier
    """


def main() -> None:
    database = ReadOnlyDatabase()
    query = metric_query()
    output = {
        "metric_contract": {
            "grain": "one row per customer tier",
            "order_count": "all joined orders; customers without orders remain in the tier",
            "paid_revenue": "SUM(amount) only where status=paid; NULL becomes 0",
        },
        "rows": database.execute(query),
        "source_tables": validate_read_only_sql(query),
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
