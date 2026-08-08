"""第24课：NL2SQL 候选、词法/规则 Guard、只读执行和图表解释。"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3


ALLOWED_TABLES = {"customers", "orders"}
FORBIDDEN = {"alter", "attach", "create", "delete", "drop", "insert", "load_extension", "pragma", "replace", "update", "vacuum"}


def generate_candidate(question: str) -> dict[str, str]:
    if "会员等级" not in question or "已支付" not in question:
        return {"candidate_id": "", "clarification": "请明确分析维度和订单状态", "sql": ""}
    sql = (
        "SELECT c.tier, ROUND(COALESCE(SUM(o.amount), 0), 2) AS paid_revenue "
        "FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id AND o.status = 'paid' "
        "GROUP BY c.tier ORDER BY c.tier"
    )
    candidate_id = "sql_" + hashlib.sha256((question + "|" + sql).encode()).hexdigest()[:10]
    return {"candidate_id": candidate_id, "clarification": "", "sql": sql}


def tokenize_sql(sql: str) -> list[str]:
    if "--" in sql or "/*" in sql or ";" in sql:
        raise ValueError("UNSAFE_SQL_SURFACE")
    return re.findall(r"[A-Za-z_][A-Za-z0-9_]*|<=|>=|<>|!=|[(),.*=<>]", sql.lower())


def guard_candidate(candidate: dict[str, str], max_rows: int = 100) -> dict[str, object]:
    sql = candidate.get("sql", "").strip()
    if not sql:
        return {"approved": False, "code": "CLARIFICATION_REQUIRED", "tables": []}
    tokens = tokenize_sql(sql)
    if not tokens or tokens[0] not in {"select", "with"}:
        return {"approved": False, "code": "READ_ONLY_SELECT_REQUIRED", "tables": []}
    blocked = sorted(set(tokens).intersection(FORBIDDEN))
    if blocked:
        return {"approved": False, "code": f"FORBIDDEN_TOKEN:{blocked[0]}", "tables": []}
    tables = [tokens[index + 1] for index, token in enumerate(tokens[:-1]) if token in {"from", "join"}]
    unknown = sorted(set(tables) - ALLOWED_TABLES)
    if unknown:
        return {"approved": False, "code": f"TABLE_NOT_ALLOWED:{unknown[0]}", "tables": sorted(set(tables))}
    normalized = " ".join(sql.split())
    if " limit " not in f" {normalized.lower()} ":
        normalized += f" LIMIT {max_rows}"
    fingerprint = normalized + "|" + ",".join(sorted(set(tables)))
    return {
        "approved": True,
        "code": "APPROVED_READ_ONLY",
        "guard_hash": hashlib.sha256(fingerprint.encode()).hexdigest()[:12],
        "sql": normalized,
        "tables": sorted(set(tables)),
    }


class GuardedExecutor:
    def __init__(self) -> None:
        self.connection = sqlite3.connect(":memory:")
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript(
            """
            CREATE TABLE customers(customer_id TEXT PRIMARY KEY, tier TEXT NOT NULL);
            CREATE TABLE orders(order_id TEXT PRIMARY KEY, customer_id TEXT, amount REAL, status TEXT);
            INSERT INTO customers VALUES ('C1','gold'),('C2','standard'),('C3','standard');
            INSERT INTO orders VALUES ('O1','C1',100,'paid'),('O2','C1',50,'paid'),('O3','C2',80,'cancelled');
            """
        )
        self.connection.execute("PRAGMA query_only = ON")
        self.execution_count = 0

    def execute(self, approval: dict[str, object]) -> list[dict[str, object]]:
        if not approval.get("approved") or not approval.get("guard_hash"):
            raise PermissionError("GUARD_APPROVAL_REQUIRED")
        sql = str(approval["sql"])
        tables = list(approval["tables"])
        fingerprint = sql + "|" + ",".join(tables)
        expected_hash = hashlib.sha256(fingerprint.encode()).hexdigest()[:12]
        if approval["guard_hash"] != expected_hash:
            raise PermissionError("GUARD_HASH_MISMATCH")
        self.execution_count += 1
        return [dict(row) for row in self.connection.execute(sql).fetchall()]


def explain(rows: list[dict[str, object]]) -> dict[str, object]:
    leader = max(rows, key=lambda row: float(row["paid_revenue"]))
    return {
        "chart": {"mark": "bar", "x": "tier", "y": "paid_revenue"},
        "summary": f"{leader['tier']} 的已支付收入最高，为 {leader['paid_revenue']:.1f}",
    }


def main() -> None:
    question = "按会员等级汇总已支付订单收入"
    candidate = generate_candidate(question)
    approval = guard_candidate(candidate)
    executor = GuardedExecutor()
    rows = executor.execute(approval)
    output = {
        "candidate_id": candidate["candidate_id"],
        "execution_count": executor.execution_count,
        "explanation": explain(rows),
        "guard": {key: approval[key] for key in ("approved", "code", "guard_hash", "tables")},
        "rows": rows,
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
