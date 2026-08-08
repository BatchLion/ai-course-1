# 第33课配套代码：Agent 终态与轨迹双重评测

一个 Agent 即使给出“看起来正确”的答案，也可能调用了禁止工具、使用非法参数或失去 Trace 关联。本示例对同一 Episode 同时检查终态、工具序列、参数合同、步数和 `case_id/trace_id`，并保留可复算的断言证据。

## 文件

- `starter.py`：事件合同与断言 Runner 骨架。
- `solution.py`：正常、越权、超时后受控恢复三条轨迹。
- `test_solution.py`：覆盖成功、禁止工具失败、关联键漂移不变量。
- `expected_output.json`：三条轨迹的稳定结果。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

正常和受控重试样本通过；越权样本返回 `passed=false`、`forbidden:write_calendar`、完整工具序列及关联键。

## 故障注入

- 把查询任务的第二步改成 `write_calendar`，禁止工具断言应失败。
- 将任一事件的 `case_id` 改成其他样本，关联键断言应失败。
- 删除 `search_docs.query` 或增加超过 `max_steps` 的调用，参数/步数断言应失败。

## 对应讲义知识点

1. `terminal_state`、工具序列、关联键和合同共同构成“四层 Agent 评测”。
2. 明确的布尔断言优先于模型 Judge，对应“确定性断言优先”。
3. 主程序用真实分母输出 passed/failed，失败样本不会被覆盖，对应可靠性指标。
4. 越权和关联漂移样本可直接进入回归集，对应“失败驱动回归集”。

## 扩展练习

为工具参数引入版本化 JSON Schema；为重试补充 `attempt` 和“仅允许一次恢复”的断言；将结果按 JSONL 追加并保证历史运行不可覆盖。
