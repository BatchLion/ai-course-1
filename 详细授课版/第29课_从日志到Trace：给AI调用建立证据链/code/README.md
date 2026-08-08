# 第29课配套代码：可闭合、可脱敏的 Trace

本目录把讲义中的 `TraceContext → Span 事件 → 脱敏 → 时间线复原` 落成一个完全离线的最小 Harness。`solution.py` 会运行一次成功链路和一次 Retriever 超时链路；所有 ID 与耗时均为教学用固定值，因此 stdout 可以和 `expected_output.json` 逐字节比较。

## 文件

- `starter.py`：留给学员补全的上下文传播与脱敏骨架。
- `solution.py`：真实创建父子 Span、闭合异常路径并只记录低敏摘要。
- `test_solution.py`：覆盖成功、超时失败、单 Trace 传播和秘密不落盘。
- `expected_output.json`：教师演示时的稳定输出基线。

## 运行与验证

在本目录执行：

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; expected=json.load(open("expected_output.json")); actual=json.loads(subprocess.check_output(["python3","solution.py"])); assert actual == expected; print("OUTPUT_OK")'
```

预期测试为 3 项通过，最后输出 `OUTPUT_OK`。程序 stdout 是单行 JSON，包含成功/失败事件数、Span 结束状态和脱敏不变量。

## 故障注入

`run_chain(fail_retriever=True)` 会让 Retriever 抛出含假 API key 的 `TimeoutError`。Trace 只保留稳定 `error_type` 与受控 `artifact_ref`，既能定位错误又不会复制异常消息。可再把 `TraceRecorder.end` 的异常路径删除，观察“开始事件无结束事件”的测试失败。

## 对应讲义知识点

1. `TraceContext` 对应“TraceContext 与父子传播”。
2. `TraceRecorder.start/end` 对应“结构化 Span 事件 Schema”。
3. `input_summary` 与异常类型映射对应“最小化采集与受控引用”。
4. 示例只报告“超时在 Retriever 被观察到”，没有宣称线上根因，对应“相关证据与根因边界”。

## 教学提示

先运行正常链路画父子树，再注入超时让学员仅凭事件复述时间线。强调固定耗时仅为可重复教学数据；生产实现应使用单调时钟、标准 Trace 载体、访问控制和留存策略。
