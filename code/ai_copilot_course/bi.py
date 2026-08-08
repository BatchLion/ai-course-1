"""Fixed-template question-to-SQL lab using defense-in-depth SQLite controls.

This is not general model-driven NL2SQL. Text guards are only one teaching layer;
the read-only connection, authorizer, progress limit, and row cap remain required.
"""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any


FORBIDDEN_SQL = re.compile(
    r"\b(insert|update|delete|drop|alter|attach|detach|pragma|replace|create)\b",
    re.IGNORECASE,
)
SQL_COMMENTS = re.compile(r"/\*.*?\*/|--[^\n]*", re.DOTALL)
ALLOWED_TABLES = {"orders"}


def build_demo_database(path: str | Path) -> None:
    connection = sqlite3.connect(path)
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS orders (
              order_id INTEGER PRIMARY KEY,
              city TEXT NOT NULL,
              amount REAL NOT NULL,
              status TEXT NOT NULL
            );
            DELETE FROM orders;
            INSERT INTO orders(city, amount, status) VALUES
              ('上海', 299.0, 'paid'),
              ('北京', 458.0, 'paid'),
              ('上海', 159.0, 'refunded'),
              ('深圳', 899.0, 'paid');
            """
        )
        connection.commit()
    finally:
        connection.close()


def nl2sql(question: str) -> tuple[str, tuple[Any, ...]]:
    """Map a small, auditable intent set to parameterized SELECT queries."""

    city_match = re.search(r"(上海|北京|深圳|广州)", question)
    city = city_match.group(1) if city_match else None
    if "退款" in question:
        if city:
            return (
                "SELECT city, COUNT(*) AS refunds FROM orders WHERE status = ? AND city = ? "
                "GROUP BY city ORDER BY refunds DESC LIMIT 20",
                ("refunded", city),
            )
        return (
            "SELECT city, COUNT(*) AS refunds FROM orders WHERE status = ? "
            "GROUP BY city ORDER BY refunds DESC LIMIT 20",
            ("refunded",),
        )
    if "销售额" in question or "金额" in question:
        if city:
            return (
                "SELECT city, ROUND(SUM(amount), 2) AS revenue FROM orders "
                "WHERE status = ? AND city = ? GROUP BY city LIMIT 20",
                ("paid", city),
            )
        return (
            "SELECT city, ROUND(SUM(amount), 2) AS revenue FROM orders "
            "WHERE status = ? GROUP BY city ORDER BY revenue DESC LIMIT 20",
            ("paid",),
        )
    if "订单" in question or "数量" in question:
        return (
            "SELECT city, COUNT(*) AS orders FROM orders GROUP BY city "
            "ORDER BY orders DESC LIMIT 20",
            (),
        )
    raise ValueError("无法识别分析意图，请明确询问销售额、退款或订单数量")


def validate_read_only(sql: str) -> None:
    normalized = SQL_COMMENTS.sub(" ", sql).strip().rstrip(";")
    if not normalized.lower().startswith("select "):
        raise PermissionError("only SELECT statements are allowed")
    if FORBIDDEN_SQL.search(normalized):
        raise PermissionError("forbidden SQL keyword")
    if ";" in normalized:
        raise PermissionError("multiple statements are not allowed")
    if not re.search(r"\blimit\s+\d+", normalized, re.IGNORECASE):
        raise PermissionError("query must include LIMIT")
    tables = {
        match.group(1).lower()
        for match in re.finditer(r"\b(?:from|join)\s+([A-Za-z_][A-Za-z0-9_]*)", normalized, re.IGNORECASE)
    }
    if not tables or not tables <= ALLOWED_TABLES:
        raise PermissionError("query references a table outside the allowlist")


def run_read_only(
    path: str | Path,
    sql: str,
    params: tuple[Any, ...] = (),
    *,
    max_rows: int = 100,
    max_progress_callbacks: int = 2000,
) -> list[dict[str, Any]]:
    validate_read_only(sql)
    uri = f"file:{Path(path).resolve()}?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    connection.row_factory = sqlite3.Row
    try:
        read_action = getattr(sqlite3, "SQLITE_READ", 20)

        def authorizer(action: int, arg1: str | None, _arg2: str | None, _db: str | None, _source: str | None) -> int:
            if action == read_action and arg1 not in ALLOWED_TABLES:
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        callbacks = 0

        def progress() -> int:
            nonlocal callbacks
            callbacks += 1
            return int(callbacks > max_progress_callbacks)

        connection.set_authorizer(authorizer)
        connection.set_progress_handler(progress, 100)
        cursor = connection.execute(sql, params)
        rows = cursor.fetchmany(max_rows + 1)
        if len(rows) > max_rows:
            raise RuntimeError("query exceeded maximum result rows")
        return [dict(row) for row in rows]
    finally:
        connection.close()
