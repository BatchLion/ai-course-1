# 第23课配套代码：只读 SQL 基线

本课先用人工 SQL 建立可信基线，而不是直接进入 NL2SQL。示例明确行粒度和指标口径，用 `LEFT JOIN` 保留无订单客户，用条件 `SUM` 与 `COALESCE` 处理取消订单和 NULL。

## 运行与测试

```bash
cd "详细授课版/第23课_Schema阅读分析问题拆解与只读SQL基线/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

预期输出见 `expected_output.json`：gold 有 2 个订单、已支付收入 150；standard 有 1 个取消订单且另有无订单客户，收入为 0 而不是 NULL。

## 代码—讲义对应

- `metric_contract`：先固定 grain 与口径，再看 SQL。
- `metric_query`：主外键 JOIN、条件聚合与 NULL 语义。
- `validate_read_only_sql`：单语句、只读动词、表白名单。
- `PRAGMA query_only` / 变更计数：数据库层第二道只读不变量。
- progress handler：给分析查询设置资源预算。

## 故障注入

把查询改成 `UPDATE`、追加第二条语句、访问 `secrets` 或加入 SQL 注释，分别验证只读动词、单语句、表 allowlist 和注释规则。即使文本检查漏掉写操作，SQLite `query_only` 仍会拒绝。

这是 SQLite 教学基线；生产权限必须由数据库只读账号、超时和行/字节上限共同实现。
