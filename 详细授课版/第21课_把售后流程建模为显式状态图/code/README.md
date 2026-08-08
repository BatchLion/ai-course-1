# 第21课配套代码：显式售后状态图

本目录用不可变式状态更新模拟 LangGraph 核心思想，不依赖框架。每个节点只有一个责任，转换校验来源状态，事件与版本进入 checkpoint；关闭状态是显式终止条件，步数预算阻断意外循环。

## 运行与测试

```bash
cd "详细授课版/第21课_把售后流程建模为显式状态图/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

预期输出见 `expected_output.json`：路径为 `classify -> retrieve -> draft -> close`，最终 `closed`，事件数和版本都为 4。

## 代码—讲义对应

- `initial_state`：可恢复事实，而非隐藏对话变量。
- `_transition`：状态前置条件、幂等节点和事件记录。
- `classify/retrieve/draft/close_case`：节点单一职责。
- `run_graph`：显式边、终止条件和循环预算。
- `checkpoint_id`：同一状态得到同一内容指纹。

## 故障注入

从 `received` 直接调用 `retrieve` 会得到 `INVALID_TRANSITION`；把 `max_steps` 改为 2 会得到 `STEP_BUDGET_EXCEEDED`；重复调用已完成的 `classify` 不会重复事件，展示幂等恢复语义。

生产 checkpoint 还应保存外部副作用 ID 和并发版本，本例只覆盖本课可验证最小边界。
