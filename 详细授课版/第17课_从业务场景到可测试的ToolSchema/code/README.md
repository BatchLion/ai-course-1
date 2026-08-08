# 第17课配套代码：严格 Tool Schema 与退款草稿

示例把结构校验和业务语义校验分层：Schema 拒绝未知字段、错误类型、非法枚举和非正金额；业务层用可信订单状态计算剩余可退金额。本课只到 `draft`，不会执行退款。

## 运行与测试

```bash
cd "详细授课版/第17课_从业务场景到可测试的ToolSchema/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

稳定输出见 `expected_output.json`：订单 A12 已退 100 元，申请 399 元会得到 `AMOUNT_EXCEEDS_REMAINING` 和建议上限 `299.00` 元。

## 代码—讲义对应

- `refund_schema`：机器可执行的字段形状契约。
- `validate_args`：`additionalProperties=false` 的默认拒绝。
- `draft_refund`：可信资源读取、跨字段规则、统一 `ToolResult`。
- `money`：用 Decimal 拒绝 NaN、Infinity、布尔值和超过两位小数的金额。
- `action_level=draft`：显式表达无资金副作用。

## 故障注入

加入 `instruction` 字段模拟模型夹带自由文本；依次注入 `NaN`、`Infinity`、`True` 和 `1.001` 验证金额边界；改用 `currency=USD` 模拟业务币种冲突。测试还会核对失败前后订单对象完全相同。

课堂练习从 `starter.py` 开始，先为未知字段、超额金额和不变性写测试，再补实现。
