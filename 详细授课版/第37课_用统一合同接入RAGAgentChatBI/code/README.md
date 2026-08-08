# 第37课配套代码：统一合同与封闭错误码

RAG、Agent、ChatBI 通过显式 Registry 返回同一 `Result`。错误码由 `ErrorCode` 封闭枚举定义；Adapter 即使把秘密或自由文本误当错误码抛出，也会被统一映射为 `MODULE_FAILED`，不会进入标准响应。

## 文件

- `starter.py`：Result、错误码枚举和 Registry TODO。
- `solution.py`：三模块成功/失败、重复保护、未知模块及非法错误码降级。
- `test_solution.py`：覆盖统一成功合同、通用异常隔离、秘密型错误码和注册不变量。
- `expected_output.json`：稳定能力与错误码摘要。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

预期三模块成功合同一致；已分类失败返回封闭错误码；意外异常和非法错误码都返回 `MODULE_FAILED`。

## 故障注入

- ChatBI 抛出含私有连接细节的普通异常：响应不得复制 message。
- 自定义 Adapter 抛出 `ModuleError("TEST_SECRET_DO_NOT_USE")`：响应只能得到 `MODULE_FAILED`。
- 重复注册或调用未知模块：分别明确失败和返回 `UNKNOWN_MODULE`。

## 讲义对应点

Result 固定模块、状态、数据、引用、trace_id 和错误码；Registry 显式声明能力；已知错误必须先进入经评审的封闭枚举；最后一道异常边界隔离故障且不泄露细节。

生产系统应为每个错误码定义 retryable、用户文案、降级和遥测引用；自由文本细节只能进入权限受控的遥测制品。
