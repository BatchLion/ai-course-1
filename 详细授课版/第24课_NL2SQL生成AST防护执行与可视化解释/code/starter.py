"""第24课练习起点：固定模板、参数合同与查询预算。"""


def validate_select_sql(sql):
    # TODO: 拒绝非 SELECT、星号、未知列/表/函数、多 JOIN、注释/多语句和无界 LIMIT。
    raise NotImplementedError("实现保守查询守卫")


def prepare_query(candidate):
    # TODO: 只接受允许的 template_id，校验参数 Schema，并绑定模板版本与哈希。
    raise NotImplementedError("实现固定模板准备阶段")


def execute_prepared(path, prepared, *, progress_budget=20_000):
    # TODO: 重新验证可信模板与哈希，用绑定参数、mode=ro、query_only 和步数预算执行。
    raise NotImplementedError("实现受限执行器")


if __name__ == "__main__":
    print("TODO: 完成后运行 python3 solution.py 对照 expected_output.json")
