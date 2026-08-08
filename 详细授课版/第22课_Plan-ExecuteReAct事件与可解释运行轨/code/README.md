# 第22课配套代码：安全事件、检查点与可重放运行轨

本例演示 Plan-Execute/ReAct 的工程化事件合同：日志只接受白名单字段，`reason_code` 必须来自枚举；原始目标、完整观察、令牌和个人信息不进入日志。成功与失败轨都可校验，内容寻址检查点可在不改动原时间戳的情况下重放。

## 运行与测试

在仓库根目录进入本课 `code` 目录后执行：

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
```

第一条命令的稳定 JSON 应与 `expected_output.json` 完全一致；第二条覆盖成功、工具失败、安全字段不变量、未知原因码、未闭合动作和检查点重放。

## 代码—讲义对应

- `emit_event`：对应“事件不是调试字符串”，统一序号、节点、状态、受控原因码和确定性时间。
- `_safe_details` / `redact_text`：对应“最小必要记录”，先白名单、再脱敏，拒绝原始 prompt/observation。
- `TraceStore` / `replay_events`：对应 checkpoint 与 replay；快照内容寻址、深拷贝、保留原始时间线。
- `validate_trace`：对应 action 必须被 success/error 闭合，以及单一运行 ID、字段集合、原因码等工程不变量。
- `replay_answer`：只用获准的政策 ID 与天数重建答案，不依赖隐藏内存。

## 故障注入

- `MockTools(fail_lookup=True)` 生成受控的 `TOOL_TIMEOUT`，不会把异常堆栈或参数写入事件。
- 把 `max_actions` 设为 1，得到 `ACTION_BUDGET_EXCEEDED`。
- 向 `emit_event` 传入 `raw_prompt` 或自由文本原因码，验证安全合同会立即拒绝。
- 删除 `TOOL_SUCCEEDED` 事件，`validate_trace` 会报 `ACTION_WITHOUT_RESULT`。

课堂可进一步讨论：生产系统中的访问控制、保留期限、密钥轮换、跨服务 trace 关联和符合隐私法规的删除策略。
