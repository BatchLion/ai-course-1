# 第24课配套代码：固定模板优先的 NL2SQL 安全管线

模型不直接产生可执行 SQL，只选择应用发布的 `template_id` 并填写参数。应用层重新取得不可变模板，校验版本与哈希、参数 Schema、列/表/函数/JOIN/LIMIT 合同，然后用绑定参数在只读连接和 SQLite 步数预算内执行。这比“只看 SQL 是否以 SELECT 开头”多了数层独立防线。

## 运行与测试

在本课 `code` 目录执行：

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
```

输出应与 `expected_output.json` 完全一致。测试包含成功聚合，以及 `SELECT *`、未知列/表/函数、笛卡尔积、过多 JOIN、多语句、无 LIMIT、模板冒充、参数越界、哈希篡改与预算耗尽攻击。

## 代码—讲义对应

- `choose_template`：自然语言只映射到批准模板和结构化参数，不把模型文本送给数据库。
- `prepare_query`：校验允许列表与参数 Schema，绑定模板 ID、版本和 SHA-256 provenance。
- `validate_select_sql`：教学版保守结构守卫，显式限制 SELECT 列、函数、表、JOIN 数和 LIMIT。
- `execute_prepared`：执行前重新从可信注册表取模板，拒绝 TOCTOU 式哈希篡改；连接使用 `mode=ro` 与 `query_only`。
- progress handler：限制 SQLite 虚拟机步数，慢查询确定性失败为 `QUERY_BUDGET_EXCEEDED`。

## 故障注入

- 把准备结果的 `template_sha256` 改一位，观察 provenance 校验拒绝。
- 将预算降为 1，查询在产生结果前中断。
- 在练习中加入 `randomblob`、`SELECT *` 或第二个 JOIN，逐层观察守卫原因码。
- 传入 `status=cancelled`，参数枚举会拒绝未审批口径。

注意：本例的正则守卫是便于离线课堂运行的纵深防御示范，不是完整 SQL AST parser。生产系统应使用支持目标数据库方言的解析器，对解析后的 AST 做同等 allowlist 校验；固定模板仍应作为高风险场景的首选。
