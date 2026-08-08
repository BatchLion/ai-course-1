# 第32课配套代码：硬门与 Pareto 决策

本示例不把质量、成本、延迟和风险压成一个“看似客观”的总分。它先拒绝未过安全门或指标不完整的候选，再找出不能被其他候选全面支配的 Pareto 集合，最后从集合中选择可通过配置切换的默认与 fallback。

## 文件

- `starter.py`：硬门、指标方向和支配判断骨架。
- `solution.py`：完整性检查、Pareto 算法与可逆默认选择。
- `test_solution.py`：覆盖正常权衡、缺失/NaN 失败、blocked 与 dominated 排除。
- `expected_output.json`：固定示例的决策记录。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

预期 Pareto 集合为 `balanced / budget / high_quality`；`unsafe` 被硬门阻断，`missing_risk` 因数据不完整退出，`dominated` 被全面支配。

## 故障注入

- 删除候选的两条失败记录并重算均值：在真实管线中，完整性门应先报样本缺失，本示例用“缺指标不得填零”展示同一原则。
- 把 `cost` 方向改为 `max`，支配测试会暴露“成本越高越好”的逻辑错误。
- 将 `gates_passed=False` 的候选强行加入前沿，工程不变量测试会失败。

## 对应讲义知识点

1. `validate_candidate`：硬门与软权重、失败切片与完整性。
2. `dominates/pareto_analysis`：Pareto 前沿及指标方向。
3. `choose_reversible_defaults`：可逆 Decision Record；默认和 fallback 都来自可接受集合。
4. `statuses`：让每个排除结论可解释，而不是静默丢弃样本。

## 扩展练习

为每项指标加入置信区间与样本量，在区间重叠时输出“需要更多数据”；再把默认选择规则保存为版本化配置，而不是硬编码在部署脚本中。
