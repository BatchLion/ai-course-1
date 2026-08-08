# 第33课配套代码：结果、轨迹与恢复断言

本示例同时验证最终答案或拒答、工具参数、attempt 连续性、outcome、重试上限、失败后恢复/安全退出、关联键和 `evidence_ref`。两次 timeout 后伪造 `answered` 不再可能通过。

## 文件

- `starter.py`：工具事件和整条 Episode 断言 TODO。
- `solution.py`：正常、越权、一次超时后恢复三条真实事件轨迹。
- `test_solution.py`：覆盖正确答案、禁止工具、全超时假恢复、错误 attempt/答案/证据。
- `expected_output.json`：稳定终态与轨迹证据。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

正常和受控恢复样本通过；越权样本保留 `forbidden:write_calendar`。测试还证明连续 timeout、错误答案或缺证据不能靠终态字符串蒙混过关。

## 故障注入

- 把第二次调用 outcome 保持为 timeout，`recovery_or_safe_exit` 必须失败。
- attempt 从 2 开始或超过 `max_retries`，序列/上限断言失败。
- 终态写 `answered` 但答案错误或 `evidence_ref` 为空，结果断言失败。

## 讲义对应点

终态、工具轨迹、恢复可靠性和证据关联构成四层 Agent 评测；确定性断言优先检查可观察合同；每次结果保留真实分母、case_id、trace_id 和失败断言，可直接进入回归集。

语义开放题仍可增加人工或 Judge 复核，但不得替代工具权限、参数、尝试次数、恢复和证据引用等确定性检查。
