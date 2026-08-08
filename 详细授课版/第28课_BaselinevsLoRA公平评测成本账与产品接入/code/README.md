# 第28课配套代码：Baseline vs LoRA 公平评测

本例强制两个方案使用同一 test ID 顺序、数据哈希、预处理、标签映射和指标版本，再做逐题 win/loss/tie。决策同时纳入 complaint 硬门、P95、月成本、统一 adapter contract 和 baseline 回滚。

## 运行与测试

```bash
cd "详细授课版/第28课_BaselinevsLoRA公平评测成本账与产品接入/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

预期输出见 `expected_output.json`：LoRA 逐题 3 win、1 loss、4 tie，整体 accuracy 从 0.625 升到 0.875；但 complaint recall 只有 0.5，结论只能是 `PILOT_POLICY_5_PERCENT`，不是全量替换。

## 代码—讲义对应

- `validate_paired_runs`：冻结 Test Set 和完全相同评测协议。
- `paired_compare`：逐 case 配对增益，而非不相干总分。
- `slice_recall`：关键类别硬门不能被大类收益抵消。
- `classifier_adapter`：两种模型共用 label/probabilities/version/fallback 契约。
- `release_decision`：质量、P95、成本、Pilot 范围和 rollback 一起交付。

## 故障注入

删除 candidate 的一个 test ID 会得到 `UNFAIR_COMPARISON`；把 P95 改为 250 会转为 `REJECT`；修复 complaint 两题后才有资格重新评估 Adopt。adapter 概率和不为 1 会在接入前失败。

这里的 LoRA 预测是冻结的教学 fixture，不是模型训练结果；它只验证公平评测与决策边界。
