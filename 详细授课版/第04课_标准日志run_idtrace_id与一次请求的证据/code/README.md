# 第04课配套代码：四 Span JSONL 与默认脱敏

本实验生成 request、llm、parser、response 四个 span。为满足课程包统一 stdout 合同，solution.py 输出一个 JSON 对象，其中 jsonl_lines 的每个字符串都是可独立解析的一条 JSONL 事件。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

默认输出使用注入的固定时间与耗时，因此与 expected_output.json 完全一致；生产边界可改为真实墙钟和 perf_counter。

## 观察点

- 四个 span 共用 trace_id，span_id 唯一，子 span 指向请求根 span。
- 每条事件包含 timestamp、duration_ms、status 与结构化 attributes。
- phone、email、authorization、api_key 在任意嵌套深度变为 ***。
- prompt、raw_response、message 等禁止原文字段统一变为 [omitted]。

## 故障注入

Mock 的 Prompt、解析错误原文、手机号、假 API Key 和响应错误详情都被放入输入 fixture；最终四条 JSONL 全文中均不得出现这些值。空 ID、非法状态和负耗时会显式失败。

## 与讲义和实验的对应

对应“结构化事件、trace/span 证据链、耗时语义与日志边界脱敏”。parser 失败只记录 schema_error_count，response 仍留下安全502事件。
