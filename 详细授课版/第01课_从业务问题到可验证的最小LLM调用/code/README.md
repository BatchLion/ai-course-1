# 第01课配套代码：可验证的最小 LLM 调用

本目录把讲义中的“请求链、Prompt 契约、LLMClient 与确定性 Mock”落成一个离线实验。参考实现没有网络调用或 API Key；同一输入会得到完全相同的 JSON。

## 运行与测试

在本目录执行：

    python3 solution.py
    python3 -m unittest -q test_solution.py

第一条命令的标准输出应与 expected_output.json 完全一致。starter.py 保留了课堂 TODO，solution.py 是可对照的参考实现。

## 观察点

- build_prompt 在模型调用前拒绝空目标和缺失上下文。
- MockLLMClient 只接受 CONTRACT:v1，并记录 call_count。
- run_assistant 依赖统一客户端边界，不读取供应商配置。
- 输出字段对应讲义的“目标、约束、待确认项”。

## 故障注入

把 context 改为空字符串，调用应在 Mock 运行前抛出 context is required；删除 Prompt 中的 CONTRACT:v1，应抛出 unsupported prompt contract。测试还会比较两次结果，防止时间、随机数等非确定因素混入。

## 与讲义和实验的对应

代码演示对应“LLM 应用请求链、Prompt 契约五要素、依赖倒置与确定性 Mock”。课堂实验可在 starter.py 中补齐缺失上下文策略，再用 test_solution.py 把成功、前置拒绝和确定性作为验收标准。
