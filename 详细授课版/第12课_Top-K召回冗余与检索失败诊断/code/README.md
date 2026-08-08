# 第12课配套代码：检索指标与冗余诊断

本实验保留逐题完整排名，计算 Hit@5、MRR 与重复文档率，再启用 per_document_limit=2 对照指标变化。限制只影响排序后的选择层，不改变权限边界。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

stdout 同时给出 baseline 和 limited，可由 per_case 复算，并与 expected_output.json 完全一致。

## 观察点

- Hit@K 只判断前K是否至少命中，MRR 的 rank 从1开始。
- limit_per_document 保持原排名相对顺序。
- 汇总指标之外仍保留 case_id、top_docs、hit 和 rr。
- 指标改善与潜在损失同时可见，不用单一总分掩盖失败题。

## 故障注入

传入 k=0、limit=0 或空 cases 会显式失败。把 relevant 文档的唯一块放在同文档冗余块之后，可观察限制策略如何改变 Top-5。

## 与讲义和实验的对应

对应“Top-K、Hit@K、MRR、冗余与失败分类”。guided lab 的每文档最多两块、两套逐题结果及指标对照已经形成可复现实验。
