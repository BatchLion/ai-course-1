# 第29课配套代码：finally 闭合与旁路遥测

本示例用真正的 `@contextmanager` 管理根 Span 和三个组件 Span。正常、受控超时和非预期异常都由 `finally` 写结束事件；遥测 writer 故障被降级为低敏诊断，不会把成功业务改成失败，也不会覆盖原业务异常。

## 文件

- `starter.py`：`safe_emit` 和 Span 上下文管理器 TODO。
- `solution.py`：父子传播、任意异常闭合、异常类型脱敏及故障 writer。
- `test_solution.py`：覆盖成功、Retriever 超时、Generator 非预期异常、writer 全失败和秘密不落盘。
- `expected_output.json`：稳定 JSON 证据。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

预期正常链路 8 个事件全部闭合；Retriever 与根 Span 在超时下标为 error；Generator 的非预期异常仍闭合；writer 的 8 次写入全部失败时业务仍为 `answer_ready`。

## 故障注入

- `run_chain(fail_component="retriever")`：异常文本含假 API key，只记录 `TimeoutError` 和受控引用。
- `run_chain(fail_component="generator")`：验证并非只有预设超时才能闭合。
- `run_chain(writer=FailingWriter())`：验证遥测旁路失败不改变业务结果。

## 讲义对应点

`span` 的 `try/except/finally` 对应代码精讲核心；`TraceContext` 保持同一 trace 的父子关系；`emit` 的低敏降级对应 writer 故障演示；异常消息不进入事件，对应最小化采集与受控引用。

生产实现仍应采用单调时钟、标准传播载体、遥测健康指标、访问控制和留存策略；本例固定耗时只为跨机器确定性。
