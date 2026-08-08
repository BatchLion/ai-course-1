# 第22课配套代码：Plan-Execute/ReAct 事件轨

示例把 Agent 的计划、动作、观察、决策摘要、完成或失败都写成稳定事件。成功轨可重放最终答案；超时轨能直接定位首个失败工具，不依赖自然语言猜测。

## 运行与测试

```bash
cd "详细授课版/第22课_Plan-ExecuteReAct事件与可解释运行轨/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

`expected_output.json` 同时包含成功时间线和 `TOOL_TIMEOUT` 失败时间线，便于课堂逐事件讲解。

## 代码—讲义对应

- `run_agent`：Plan-Execute 骨架和 ReAct 的行动—观察循环。
- `add_event`：严格递增序号与结构化 payload。
- `validate_trace`：每个 action 必须由 observation 或 error 闭合。
- `replay_answer`：只用冻结事件重建最终结果。
- `root_cause`：失败工具、动作 ID 和错误码组成根因时间线。

## 故障注入

使用 `MockTools(fail_lookup=True)` 得到可审计超时；把 `max_actions` 设为 1，在任何工具调用前触发预算失败；删除一条 `observation_received`，`validate_trace` 会输出 `ACTION_WITHOUT_OBSERVATION`。

真实系统还应记录 trace ID、耗时、输入输出哈希和脱敏策略；本例专注事件顺序与可重放不变量。
