"""第24课：模型选固定查询模板，应用层守卫并在只读预算内执行。"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class QueryTemplate:
    template_id: str
    version: str
    sql: str
    parameter_schema: dict[str, object]


PAID_REVENUE_SQL = """
SELECT
    c.tier AS customer_tier,
    COUNT(o.order_id) AS paid_orders,
    ROUND(SUM(o.amount), 2) AS paid_revenue
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
WHERE o.status = :status
GROUP BY c.tier
ORDER BY paid_revenue DESC
LIMIT 20
""".strip()

TEMPLATES = {
    "paid_revenue_by_tier": QueryTemplate(
        template_id="paid_revenue_by_tier",
        version="2.0.0",
        sql=PAID_REVENUE_SQL,
        parameter_schema={"status": {"enum": ["paid"], "type": "string"}},
    )
}
ALLOWED_TABLES = {"customers", "orders"}
ALLOWED_COLUMNS = {
    "c": {"customer_id", "tier"},
    "o": {"amount", "customer_id", "order_id", "status"},
}
ALLOWED_FUNCTIONS = {"AVG", "COUNT", "MAX", "MIN", "ROUND", "SUM"}
FORBIDDEN_KEYWORDS = {"ALTER", "ATTACH", "CREATE", "DELETE", "DETACH", "DROP", "INSERT", "PRAGMA", "REPLACE", "UPDATE", "VACUUM"}


def validate_select_sql(sql: str) -> dict[str, object]:
    """教学用保守守卫；生产环境应换成目标方言 AST parser。"""
    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("EMPTY_SQL")
    if ";" in sql or "--" in sql or "/*" in sql or "\x00" in sql:
        raise ValueError("SQL_DELIMITER_OR_COMMENT_REJECTED")
    normalized = " ".join(sql.upper().split())
    if not normalized.startswith("SELECT "):
        raise ValueError("ONLY_SELECT_ALLOWED")
    words = set(re.findall(r"\b[A-Z_][A-Z0-9_]*\b", normalized))
    forbidden = words & FORBIDDEN_KEYWORDS
    if forbidden:
        raise ValueError("FORBIDDEN_KEYWORD")
    if re.search(r"(^|[\s,(.])\*($|[\s,)])", normalized):
        raise ValueError("SELECT_STAR_REJECTED")

    functions = set(re.findall(r"\b([A-Z_][A-Z0-9_]*)\s*\(", normalized))
    unknown_functions = functions - ALLOWED_FUNCTIONS
    if unknown_functions:
        raise ValueError("FUNCTION_NOT_ALLOWED")

    table_refs = re.findall(r"\b(?:FROM|JOIN)\s+([A-Z_][A-Z0-9_]*)", normalized)
    if not table_refs or set(name.lower() for name in table_refs) - ALLOWED_TABLES:
        raise ValueError("TABLE_NOT_ALLOWED")
    if len(re.findall(r"\bJOIN\b", normalized)) > 1:
        raise ValueError("TOO_MANY_JOINS")
    from_segment = re.split(r"\b(?:WHERE|GROUP BY|ORDER BY|LIMIT)\b", normalized.split(" FROM ", 1)[1], maxsplit=1)[0]
    if "," in from_segment:
        raise ValueError("CARTESIAN_JOIN_REJECTED")

    for alias, column in re.findall(r"\b([A-Z])\.([A-Z_][A-Z0-9_]*)\b", normalized):
        if alias.lower() not in ALLOWED_COLUMNS or column.lower() not in ALLOWED_COLUMNS[alias.lower()]:
            raise ValueError("COLUMN_NOT_ALLOWED")
    limit_match = re.search(r"\bLIMIT\s+(\d+)\s*$", normalized)
    if not limit_match or int(limit_match.group(1)) > 100:
        raise ValueError("SAFE_LIMIT_REQUIRED")
    return {"functions": sorted(functions), "join_count": normalized.count(" JOIN "), "tables": sorted(name.lower() for name in table_refs)}


def template_digest(template: QueryTemplate) -> str:
    payload = {
        "parameter_schema": template.parameter_schema,
        "sql": template.sql,
        "template_id": template.template_id,
        "version": template.version,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def validate_parameters(template: QueryTemplate, parameters: dict[str, object]) -> None:
    if not isinstance(parameters, dict) or set(parameters) != set(template.parameter_schema):
        raise ValueError("PARAMETER_SCHEMA_MISMATCH")
    for name, rule in template.parameter_schema.items():
        value = parameters[name]
        if rule["type"] == "string" and not isinstance(value, str):
            raise ValueError("PARAMETER_TYPE_MISMATCH")
        if value not in rule["enum"]:
            raise ValueError("PARAMETER_VALUE_NOT_ALLOWED")


def choose_template(question: str) -> dict[str, object]:
    if "收入" not in question or "等级" not in question:
        raise ValueError("NO_APPROVED_TEMPLATE")
    return {"parameters": {"status": "paid"}, "template_id": "paid_revenue_by_tier"}


def prepare_query(candidate: dict[str, object]) -> dict[str, object]:
    if set(candidate) != {"parameters", "template_id"}:
        raise ValueError("INVALID_CANDIDATE_FIELDS")
    template_id = candidate["template_id"]
    if template_id not in TEMPLATES:
        raise ValueError("TEMPLATE_NOT_ALLOWED")
    template = TEMPLATES[str(template_id)]
    validate_select_sql(template.sql)
    validate_parameters(template, candidate["parameters"])
    return {
        "parameters": dict(candidate["parameters"]),
        "template_id": template.template_id,
        "template_sha256": template_digest(template),
        "template_version": template.version,
    }


def create_fixture(path: Path) -> None:
    connection = sqlite3.connect(path)
    try:
        connection.executescript(
            """
            CREATE TABLE customers (customer_id TEXT PRIMARY KEY, tier TEXT NOT NULL);
            CREATE TABLE orders (
                order_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                status TEXT NOT NULL,
                amount REAL NOT NULL
            );
            """
        )
        connection.executemany("INSERT INTO customers VALUES (?, ?)", [("C1", "gold"), ("C2", "silver"), ("C3", "gold")])
        connection.executemany(
            "INSERT INTO orders VALUES (?, ?, ?, ?)",
            [
                ("O1", "C1", "paid", 100.0),
                ("O2", "C2", "paid", 50.0),
                ("O3", "C3", "paid", 200.0),
                ("O4", "C1", "cancelled", 999.0),
            ],
        )
        connection.commit()
    finally:
        connection.close()


def execute_prepared(path: Path, prepared: dict[str, object], *, progress_budget: int = 20_000) -> list[dict[str, object]]:
    if set(prepared) != {"parameters", "template_id", "template_sha256", "template_version"}:
        raise ValueError("INVALID_PREPARED_QUERY")
    template_id = prepared["template_id"]
    if template_id not in TEMPLATES:
        raise ValueError("TEMPLATE_NOT_ALLOWED")
    template = TEMPLATES[str(template_id)]
    if prepared["template_version"] != template.version or prepared["template_sha256"] != template_digest(template):
        raise ValueError("TEMPLATE_PROVENANCE_MISMATCH")
    validate_select_sql(template.sql)
    validate_parameters(template, prepared["parameters"])
    if not isinstance(progress_budget, int) or isinstance(progress_budget, bool) or progress_budget < 1:
        raise ValueError("INVALID_PROGRESS_BUDGET")

    connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    connection.execute("PRAGMA query_only = ON")
    steps = 0

    def progress() -> int:
        nonlocal steps
        steps += 1
        return int(steps > progress_budget)

    connection.set_progress_handler(progress, 1)
    try:
        rows = connection.execute(template.sql, dict(prepared["parameters"])).fetchall()
    except sqlite3.OperationalError as error:
        if "interrupted" in str(error).lower():
            raise RuntimeError("QUERY_BUDGET_EXCEEDED") from error
        raise
    finally:
        connection.close()
    return [{"customer_tier": tier, "paid_orders": count, "paid_revenue": revenue} for tier, count, revenue in rows]


def run_demo() -> dict[str, object]:
    candidate = choose_template("按客户等级统计已支付订单收入")
    prepared = prepare_query(candidate)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "warehouse.sqlite"
        create_fixture(path)
        rows = execute_prepared(path, prepared)
    guard = validate_select_sql(TEMPLATES[prepared["template_id"]].sql)
    return {
        "guard": guard,
        "parameters": prepared["parameters"],
        "rows": rows,
        "template_id": prepared["template_id"],
        "template_sha256": prepared["template_sha256"],
        "template_version": prepared["template_version"],
    }


def main() -> None:
    print(json.dumps(run_demo(), ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
