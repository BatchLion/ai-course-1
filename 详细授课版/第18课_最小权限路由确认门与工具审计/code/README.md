# 第18课配套代码：最小权限与确认门

示例用本地状态模拟退款工作流，身份与队列来自可信 `Actor`，而不是模型参数。流程严格分为 Preview、Approval、Execute，执行支持幂等重试，审计记录自动脱敏邮箱。

## 运行与测试

```bash
cd "详细授课版/第18课_最小权限路由确认门与工具审计/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

预期 JSON 见 `expected_output.json`：首次执行 `duplicate=false`，同 key 重试 `duplicate=true`，但 `transaction_count` 始终为 1。

## 代码—讲义对应

- `AccessController.allowed`：角色、工具和资源队列的默认拒绝。
- `preview` / `approve` / `execute`：确认门与权限升级边界。
- `idempotency_key`：网络重试不重复扣款。
- `consumed_previews`：批准对象原子单次消费；换 key 也不能制造第二笔退款。
- `_record` / `redact`：结构化且不泄露邮箱的审计证据。

## 故障注入

将客服的 queue 改成 `cn-west`，预览会被 `DEFAULT_DENY`；省略 approve 直接执行会得到 `APPROVAL_REQUIRED`；先用 `key-1` 成功执行，再用 `key-2` 执行同一预览会得到 `PREVIEW_ALREADY_CONSUMED`，交易数仍为 1。

`starter.py` 只保留三阶段接口，适合先写权限、未批准和重复重试测试再补代码。
