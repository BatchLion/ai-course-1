# 第02课配套代码：结构化输出与 CLI 双格式

本实验实现“模型原始文本 → JSON 解析 → Schema 级校验 → 业务对象 → json/text 渲染”的单向链路。两种输出格式共享一次模型调用和同一个已验证对象。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

标准输出应逐字节对应 expected_output.json 中的 JSON 对象。代码仅使用标准库。

## 观察点

- parse_reply 分开报告语法错误、顶层类型、字段与枚举错误。
- evidence 不仅必须是列表，列表项也必须是字符串。
- run_once 先调用一次模型，再从同一 reply 渲染两种格式。
- stdout 只含一个 JSON 值，调试信息不得混入管道。

## 故障注入

把 MockModel 的 raw 改成 {bad、数组、缺少 evidence 的对象或 confidence_flag=maybe，分别观察明确失败。把输出格式改成 xml，应在渲染层拒绝，而不是默默回退。

## 与讲义和实验的对应

对应讲义中的“结构化输出不是提示语、CLI 是协议边界、AI Coding 闭环”。guided lab 要求的 --format=json|text 在这里被收敛为 render_reply；测试中的 model.call_count=1 是“不因格式重复调用”的工程不变量。
