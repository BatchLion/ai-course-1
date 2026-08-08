# 第28课配套代码：Baseline vs LoRA 公平评测与发布门

本例把“同一测试集”变成可验证合同：每个 test ID 必须唯一，运行声明的 ID 必须等于实际 case 集合，`dataset_hash` 必须从 case 的文本、真值、slice 和顺序现场重算；预测也必须一题一条。逐题比较按 `case_id` 建索引，不依赖两个数组碰巧同序。最终决策同时纳入质量、关键 slice、延迟、月成本、生产 episode 回归和 baseline 回滚演练。

## 运行与测试

在本课 `code` 目录执行：

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
```

输出应与 `expected_output.json` 完全一致。测试覆盖逐 case 3 win/1 loss/4 tie、重复 ID、内容篡改、关键 slice Pilot、超预算、episode 回归、未验证 rollback 和非法概率。

## 代码—讲义对应

- `test_content_hash`：哈希真实 case 内容，不接受调用方自报的字符串。
- `validate_paired_runs`：冻结预处理、标签、指标与 ID；拒绝预测遗漏、重复、越界标签和内容 hash 不一致。
- `paired_compare`：baseline/candidate 分别按 ID 索引，再按冻结 cases 输出逐题标签、正确性和 outcome。
- `classifier_adapter`：统一概率、置信度、版本和低置信 fallback；拒绝 NaN、无穷、bool、负数和概率和错误。
- `release_decision`：整体质量与 complaint recall 之外，成本绝对值/倍率、P95、同一 episode set 上的工具错误/fallback/危险动作回归均是显式门。
- `deployment`：只有 baseline 版本匹配且 rollback 演练已验证，Candidate 才能 Pilot/Adopt。

## 故障注入

- 复制一个 case ID 或 prediction ID，观察唯一性守卫立即失败。
- 只改 case 文本、不更新运行数据，现场重算 hash 会揭示测试集漂移。
- 把月成本改为 9000，质量再高也会 `REJECT`。
- 将 Candidate 工具错误率改为 0.2，触发 episode 回归门。
- 把 `rollback_verified` 改为 false 或 rollback 版本指向 Candidate，发布被阻断。

这里的 LoRA 预测是冻结教学 fixture，不是模型训练效果证据。真实评测还应给指标加置信区间、统计检验，记录线上流量分配，并把成本用实际 token/GPU/人工复核账单回填。
