# 第37课配套代码：RAG、Agent、ChatBI 统一合同

本示例用显式 Registry 接入三个本地 Mock 模块。Adapter 必须返回统一 `Result`：无论成功失败，都有模块名、状态、`citations`、`trace_id` 和稳定错误码；任一模块异常不会终止其他模块，也不会把底层连接串或个人路径带到响应。

## 文件

- `starter.py`：`Result` 数据类与 Registry TODO。
- `solution.py`：三模块 Adapter、六条成功/失败 smoke 路径和低敏异常边界。
- `test_solution.py`：覆盖三模块成功、ChatBI 故障隔离、秘密不泄露、重复/未知模块。
- `expected_output.json`：稳定能力与错误码摘要。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

预期能力为 `agent/chatbi/rag`；三成功均符合合同，三失败均被隔离，ChatBI 底层假连接串不出现在标准响应。

## 故障注入

- 对每个 Adapter 传入 `force_error=True`。
- ChatBI 抛出含假 token 和本机路径的意外异常，Registry 只返回 `MODULE_FAILED`。
- 重复注册同名模块，确认不允许静默覆盖。
- 调用不存在模块，确认仍返回带原 `trace_id` 的 `UNKNOWN_MODULE`。

## 对应讲义知识点

1. `Result` 与三个 Adapter：ModuleAdapter 边界合同。
2. `ModuleRegistry.register/capabilities`：显式能力声明和重复保护。
3. Mock Adapter 与调用时参数：配置分层；真实秘密不进入代码或输出。
4. `invoke` 的已知/意外异常分层：统一错误合同与故障隔离。

## 工程边界

最后一道 `except Exception` 只负责保护调用者，不能替代模块内部的精确错误分类。生产系统应在受控遥测中保存异常关联引用，并为每个稳定错误码定义是否可重试、如何降级和怎样告知用户。
