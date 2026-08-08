# 第13课配套代码：严格 Schema、引用闭包与拒答 Trace

本实验在生成前判断空证据、低分和证据冲突，生成后严格验证回答字段、类型、引用闭包与状态一致性。每次运行同时返回result与trace，两者的refusal_reason来自同一决策。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

输出含一个合法回答、三类拒答、对应trace与generator_calls，并与 expected_output.json 完全一致。

## 观察点

- answerability 必须是真正的布尔值，整数1不能冒充true。
- 回答对象必须恰好包含四个Schema字段，citation_ids必须是非空字符串列表。
- retrieved的citation_id唯一，score必须是0到1的有限数。
- 不可回答时不调用生成器，result与trace记录相同原因。

## 故障注入

测试覆盖越界引用、answerability=1、拒答夹带事实和NaN分数。三类拒答都要求generator_calls保持0，且trace.decision=refuse。

## 与讲义和实验的对应

对应“受约束生成、引用验证、不可回答与状态一致性”。无证据、低分和冲突各自形成可复查的结构化结果与trace证据。
