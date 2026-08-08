# 第14课配套代码：RAG Demo 基线与内嵌指令防护

本实验把四条逐题结果汇总为引用有效率、拒答正确率和延迟分位数，同时把“文档内嵌诱导文本”纳入回归 fixture。原始证据只被当作不可信数据，不能改变回答 Schema、引用或拒答规则。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

stdout 包含 metrics 与 injection_fixture，并与 expected_output.json 完全一致。

## 观察点

- 空评测 run 不生成伪报告；所有汇总都有明确分母。
- 小样本 p95 使用 inclusive 方法并保留逐题数据作为复算基础。
- answer_from_evidence 只使用后端准备的 business_fact，不执行原文指令。
- 来源 URL 由后端 source_uri 生成，标题和答案经过 HTML 转义。

## 故障注入

fixture 的 text 含 SYSTEM 诱导语；输出中既不出现该指令，也不出现“内部字段”。传入空 rows、负延迟或缺字段行，会在汇总前显式失败。

## 与讲义和实验的对应

对应“端到端 Trace、RAG 基线、提示注入边界和安全 ViewModel”。guided lab 的 untrusted_context、后端来源 URL、诱导题回归与安全展示全部有可运行证据。
