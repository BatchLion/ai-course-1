# 第13课配套代码：引用闭包与结构化拒答

本实验在生成前判断空证据、低分和证据冲突；只有证据合格才调用 MockGenerator。生成后再次验证引用属于当前检索集，并检查可答/拒答字段状态一致。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

输出含一个合法回答、三类拒答与 generator_calls，并与 expected_output.json 完全一致。

## 观察点

- allowed citations 只从本次 retrieved 构造。
- 未知引用不会被静默删除，而是使整次结果失败。
- 拒答的 answer/citation_ids 必须为空，reason 必须属于固定枚举。
- 三类证据问题发生在生成前，因此不会消耗或信任自由生成。

## 故障注入

将模型引用改为 outside、给拒答对象塞入事实答案、把最高分降到阈值以下或构造同一事实键的不同值，分别观察后置校验和前置拒答。

## 与讲义和实验的对应

对应“受约束生成、引用验证、不可回答与状态一致性”。guided lab 要求的三种 refusal_reason、trace 同因和“不调用自由生成”由输出及测试共同验证。
