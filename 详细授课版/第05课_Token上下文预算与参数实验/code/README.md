# 第05课配套代码：Token 预算与参数矩阵

本实验用明确标注的教学估算替代供应商 tokenizer，离线生成完整的 temperature × max_output 参数矩阵，并比较“直接截断”和“先提取目标/约束”两种上下文预算策略。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

solution.py 的单个 JSON 输出应与 expected_output.json 完全一致。

## 观察点

- token_estimate 字段明确表达“估算”，不伪称精确 token。
- product 的等价实现生成完整3×3组合，所有组合使用同一输入。
- 每一行同时保留参数、输入估算、截断和结构有效标记。
- 预算策略以字段保留情况对比，而不是只比较字数。

## 故障注入

传入 temperature=1.5、max_output=0 或空文本，观察显式 ValueError。把 max_chars 缩短可看到直接截断丢失目标/约束，而结构化提取优先保留业务验收字段。

## 与讲义和实验的对应

对应讲义中的“Token 与上下文窗口、参数实验、可复现实验记录”。guided lab 的超预算预警、直接截断基线和关键字段提取均在 compare_budget_strategies 中形成可断言结果。
