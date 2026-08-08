"""第 12 周离线参考实现。"""

from pathlib import Path
import tempfile
from ai_copilot_course.bi import build_demo_database, nl2sql, run_read_only

def main():
    with tempfile.TemporaryDirectory() as d:
        db = Path(d) / "orders.db"; build_demo_database(db)
        sql, params = nl2sql("上海销售额")
        print({"sql": sql, "params": params, "rows": run_read_only(db, sql, params)})

if __name__ == "__main__":
    main()
