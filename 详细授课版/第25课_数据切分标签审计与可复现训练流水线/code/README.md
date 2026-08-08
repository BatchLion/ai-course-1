# 第25课配套代码：可复现分类 Baseline

示例把顺序固定为“审计原始数据 → 清理 → 按 group 切分 → 只在 train 拟合 → 写 manifest”。模型只是标准库关键词基线，重点是证明数据和实验契约可信，而不是追求虚假高分。

## 运行与测试

```bash
cd "详细授课版/第25课_数据切分标签审计与可复现训练流水线/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

预期输出见 `expected_output.json`，原始审计能发现一组重复文本和一个邮箱；清理后的 6 个 group 被确定性分进 train/valid/test，manifest 绑定数据哈希与训练 IDs。

## 代码—讲义对应

- `audit_records`：重复、标签冲突与 PII 审计。
- `group_split`：客户/线程级 group 边界，杜绝跨集泄漏。
- `KeywordBaseline`：Baseline-first 的最小可解释模型。
- `build_manifest`：dataset hash、label mapping、seed、split 和 run ID。

## 故障注入

给相同规范化文本赋两个标签会触发 `CONFLICTING_LABELS`；删除到少于 3 个 group 会阻止不可信切分；在 `fit` 前预测会得到 `MODEL_NOT_FITTED`。把 seed 改为 18 可得到另一份可复现切分和不同 run 证据。

教学模型不保存 pickle，也不声称达到生产精度；下一课才评估指标和产品阈值。
