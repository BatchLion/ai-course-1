# 第06课配套代码：Embedding 直觉与稳定相似度

本实验用 sha256 分桶构造教学用稀疏向量，帮助学员观察“规范化向量点积即余弦”的机制。它不是语义模型替代品，反而刻意保留一个否定词困难样例用于诊断。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

输出中的 ranking 和 top_ids 应与 expected_output.json 一致，跨 Python 进程也不漂移。

## 观察点

- sha256 替代 Python 内置 hash，避免进程随机盐。
- 向量先 L2 归一化，cosine 再计算同维点积。
- 分数相同用 doc_id 升序作为确定性决胜规则。
- “退款 不需要 材料”保留为 hard_negative，展示词袋模型忽略否定语义的局限。

## 故障注入

传入只有标点的文本、dim=0 或不同长度向量，分别触发可读错误。把 sha256 改为 hash 后跨进程运行，可观察潜在排名漂移。

## 与讲义和实验的对应

对应“Embedding 直觉、余弦相似度、可复现版本与失败分析”。guided lab 要求的预期/实际排名和否定词偏差已进入输出与测试，后续可用重排规则形成可验证修复假设。
