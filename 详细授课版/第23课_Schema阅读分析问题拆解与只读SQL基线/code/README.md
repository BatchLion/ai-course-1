# 第23课配套代码：退款率口径与只读 SQL 基线

本例先固定业务口径，再写 SQL：退款率是“区间内已支付订单中，至少有一笔成功退款的唯一订单占比”。因此同一订单两笔退款只能计一次；时间采用 `[start, end)` 半开区间，避免相邻窗口重复；查询使用绑定参数、只读连接和结果上限。

## 运行与测试

在本课 `code` 目录执行：

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
```

程序输出应与 `expected_output.json` 完全一致。测试覆盖成功口径、重复退款、边界时刻、参数注入、只读模式、`LIMIT` 和执行预算。

## 代码—讲义对应

- `create_fixture`：用跨月边界、取消订单、失败退款和同订单重复退款构造最小反例数据。
- `REFUND_RATE_SQL`：`refund_orders` 先去重，再对区间内已支付订单聚合；`>= start AND < end` 是半开区间。
- `query_refund_rate`：只接受数据参数，不拼接 SQL；`limit` 有 1–100 的应用层边界。
- `open_read_only`：数据库文件以 URI `mode=ro` 打开，并启用 `query_only` 双保险。
- progress handler：即使查询模板固定，也限制 SQLite 虚拟机步数，防止意外重查询。

## 故障注入

- 把结束时间设为开始时间之前，观察 `INVALID_HALF_OPEN_INTERVAL`。
- 将 `limit` 改成 101，观察应用层拒绝，而不是放任大结果集。
- 将执行预算设为 1，稳定触发 `QUERY_BUDGET_EXCEEDED`。
- 尝试通过只读连接插入订单，SQLite 会拒绝写入。

课堂扩展：为时区、退款发生时间口径、部分退款、订单金额加权率和迟到数据分别写一条业务定义，再决定是否应修改 SQL。
