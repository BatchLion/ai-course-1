# 第15课配套代码：RAG 组件级评测

本目录用标准库把检索、拒答和引用质量拆成可核查指标。`score_case` 输出单题 **RR**；`evaluate_dataset` 才把多题 RR 取均值得到 **MRR**，避免讲义强调的概念混用。

## 运行与测试

```bash
cd "详细授课版/第15课_把RAG拆成可评测的检索生成与引用组件/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

输出必须与 `expected_output.json` 完全等价；可额外执行：

```bash
python3 solution.py > actual_output.json
diff -u expected_output.json actual_output.json
```

## 代码—讲义对应

- `score_case`：Recall@K、单题 RR、拒答正确性、声明支持率。
- `evaluate_dataset`：Gold set 级汇总与真正的 MRR。
- `case_scores`：保留逐题证据，支持定位“最早失效组件”。
- `starter.py`：留出核心指标实现，适合课堂结对完成。

## 故障注入

把任一题的 `retrieved_ids` 改成重复 ID，验证器会拒绝含糊排名；把可回答题的 `gold_ids` 清空，会触发数据契约错误。还可把 `q3.refused` 改为 `False`，观察拒答准确率下降而检索 MRR 不被无 gold 题污染。

预期摘要：`mean_recall_at_k=1.0`、`mrr=0.416667`、`citation_support_rate=0.75`、`refusal_accuracy=1.0`。
