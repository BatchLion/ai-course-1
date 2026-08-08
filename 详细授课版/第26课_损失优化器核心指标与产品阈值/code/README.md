# 第26课配套代码：指标、阈值与产品动作

本示例不训练大模型，而用冻结的验证概率逐步计算交叉熵、混淆矩阵、逐类指标和 macro-F1；随后应用类别阈值，把预测映射到自动路由、澄清或人工复核，并统计运营容量。

## 运行与测试

```bash
cd "详细授课版/第26课_损失优化器核心指标与产品阈值/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

预期输出见 `expected_output.json`：accuracy 为 0.8，但 complaint recall 只有 0.5；动作结果为 2 个自动、2 个澄清、1 个人工，展示单一 accuracy 隐藏的产品差异。

## 代码—讲义对应

- `cross_entropy`：真实类别低概率受到更大惩罚。
- `confusion` / `classification_metrics`：逐类 precision、recall、F1 与 macro 平均。
- `route_actions`：类别阈值、低置信澄清和 complaint 人工门。
- `threshold_version`：阈值是独立可回滚产物。

## 故障注入

把概率和改成 1.2 会在指标前失败；删掉一个类别阈值会得到 `THRESHOLD_LABELS_MISMATCH`；提高 complaint 阈值到 0.65，可观察人工数减少但澄清数增加，说明阈值必须结合成本与容量。

阈值应只在 validation 上选择，冻结后再对 test 做一次最终评估；本例没有用 test 调参。
