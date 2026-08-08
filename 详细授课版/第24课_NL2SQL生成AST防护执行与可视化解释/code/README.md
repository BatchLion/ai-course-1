# 第24课配套代码：受防护的 NL2SQL

本例把生成、审批和执行拆开：确定性 Mock 只产出候选；Guard 对 token、表和只读规则做检查并注入行数上限；执行器校验不可篡改指纹后才查询只读数据库。候选 SQL 从来不是执行授权。

## 运行与测试

```bash
cd "详细授课版/第24课_NL2SQL生成AST防护执行与可视化解释/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

预期输出见 `expected_output.json`，包含 candidate ID、guard hash、两行聚合结果、柱状图字段映射和人类可读摘要。

## 代码—讲义对应

- `generate_candidate`：Schema grounding 与缺信息澄清。
- `tokenize_sql` / `guard_candidate`：教学用词法/规则 AST 近似、表 allowlist、只读动词、LIMIT。
- `GuardedExecutor.execute`：guard hash、`query_only` 和执行计数。
- `explain`：结果到图表编码与文字解释的确定性映射。

## 故障注入

追加 `; DROP TABLE` 会在 guard 阶段失败；生成信息不足的问题会返回 `CLARIFICATION_REQUIRED`；在审批后篡改 SQL 会得到 `GUARD_HASH_MISMATCH`，且未审批路径的 `execution_count` 保持 0。

本例不是完整 SQL AST 解析器。生产环境应换成数据库方言对应的解析器、只读账号、超时、字节/行上限和审计。
