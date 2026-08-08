"""第23课练习起点：完成指标口径和只读 SQL 执行器。"""


ALLOWED_TABLES = {"customers", "orders"}


def validate_read_only_sql(sql: str, allowed_tables: set[str] = ALLOWED_TABLES) -> list[str]:
    # TODO: 单语句、SELECT/WITH、禁写关键字、表白名单。
    raise NotImplementedError


def metric_query() -> str:
    # TODO: LEFT JOIN 后按 tier 聚合；只对 paid 求和；NULL 归零。
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("先写 grain/口径卡，再补 SQL 和只读防线")
