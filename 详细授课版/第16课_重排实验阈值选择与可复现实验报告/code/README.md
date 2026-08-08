# 第16课配套代码：可复现实验与回归门

本目录把“hybrid + rerank 更好”改写为可证伪实验：冻结数据、索引、模型、种子和题目顺序，只改变检索模式；随后同时检查质量切片、P95 延迟和发布门。

## 运行与测试

```bash
cd "详细授课版/第16课_重排实验阈值选择与可复现实验报告/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

`solution.py` 的稳定 JSON 应与 `expected_output.json` 等价。预期 `gate.passed=true`，候选召回率为 `1.0`，P95 为 `210ms`。

## 代码—讲义对应

- `config_hash` / `validate_comparable`：配置快照和控制变量。
- `reciprocal_rank_fusion`：词法/向量候选的可解释融合。
- `summarize`：质量、关键切片和尾延迟同表比较。
- `regression_gate`：任一硬门失败即阻断发布。
- 冻结字段必须完整、test ID 必须唯一；NaN 配置和空高风险切片均 fail closed。

## 故障注入

把 candidate 的 `dataset_version` 改为 `v2` 或从双方同时删除它，比较都会在指标计算前失败；把一条 `high_risk` 的 `citation_supported` 改为 `False`，整体召回虽提升，发布门仍会输出 `HIGH_RISK_CITATION_BELOW_GATE`。删除整个高风险切片不会得到“满分”，而会直接阻断。NaN 配置也不得生成哈希。

`starter.py` 保留可比性、RRF 和 gate 三个核心 TODO，课堂上可先写失败测试再实现。
