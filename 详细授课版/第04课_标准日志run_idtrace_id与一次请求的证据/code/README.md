# 第04课配套代码：Trace、Span 与递归脱敏

本实验生成两条可序列化为 JSONL 的观测事件：请求根 span 与 parser.validate 子 span。为保证黄金输出稳定，示例显式传入耗时；生产环境可在边界用 perf_counter 采集后仍调用同一 make_event。

## 运行与测试

    python3 solution.py
    python3 -m unittest -q test_solution.py

solution.py 输出一个包含 events 的 JSON 对象，与 expected_output.json 完全一致。

## 观察点

- root 与 parser 使用同一 trace_id，不同 span_id。
- 子 span 的 parent_span_id 指向请求 span。
- safe 递归脱敏嵌套列表和字典，键比较大小写不敏感。
- 验证失败只记录 schema_error_count，不记录原始模型响应。

## 故障注入

把 trace_id 改为空、status 改为 success 或 duration_ms 改成负数，均应显式失败。向任意深度嵌入 phone、email、authorization 或 api_key，序列化结果中都只能出现 ***。

## 与讲义和实验的对应

对应“日志是事件不是散文、trace/span 关联、耗时语义与默认脱敏”。guided lab 的 parser.validate span 已完整落地，测试还断言错误原文和敏感值无法出现在日志证据中。
