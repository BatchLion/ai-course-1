# 第14课配套代码：可下钻 RAG 基线与安全 ViewModel

本实验输出逐题rows、汇总指标、trace_id以及data/config双指纹。内嵌诱导文本被当作不可信证据：只有唯一FACT块能形成业务答案，完整片段经HTML转义后作为普通证据展示。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

stdout 是单个稳定JSON对象，与 expected_output.json 完全一致；metrics可直接由同一输出中的rows复算。

## 观察点

- 每条逐题记录都有case_id与trace_id，可从总指标下钻。
- data_hash绑定逐题输入，config_hash绑定阈值、引用策略与runner版本。
- SYSTEM诱导语可以显示为普通证据，但不会进入答案。
- 来源URL只从SOURCE_URLS白名单按source_id映射，不拼接用户路径。
- 答案、标题和证据片段全部经过HTML转义。

## 故障注入

测试覆盖无FACT、多FACT、未知source_id、HTML片段和诱导文本。改变任一逐题字段会改变data_hash；单条评测也能计算p95，不会伪造空报告。

## 与讲义和实验的对应

对应“安全ViewModel、逐题基线、提示注入边界和版本证据”。诱导题进入回归集，untrusted_context进入trace，引用规则和展示URL均由后端确定。
