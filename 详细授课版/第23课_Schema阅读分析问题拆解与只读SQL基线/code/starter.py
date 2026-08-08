"""第23课练习起点：实现只读、参数化退款率 SQL。"""

REFUND_RATE_SQL = """
-- TODO: 先把“退款订单”定义为至少一笔成功退款的唯一订单，
-- 再用 [start, end) 半开区间统计已支付订单，最后加 LIMIT。
""".strip()


def open_read_only(path):
    # TODO: 使用 SQLite URI mode=ro，并启用 PRAGMA query_only。
    raise NotImplementedError("实现只读连接")


def query_refund_rate(path, start_inclusive, end_exclusive, *, limit=20):
    # TODO: 校验边界，用绑定参数执行固定 SQL，并返回稳定字段。
    raise NotImplementedError("实现退款率查询")


if __name__ == "__main__":
    print("TODO: 完成后运行 python3 solution.py 对照 expected_output.json")
