# 第38课配套代码：v1.0.0-rc1 可阻断发布门

本示例把“测试、质量、安全都通过才发布”写成真正的控制流：任何门失败或超时都返回非零、制品为空且打包器调用次数为零；全部通过后才生成带版本、大小与 SHA-256 的 manifest。

## 文件

- `starter.py`：Gate、打包与 fail-closed 编排骨架。
- `solution.py`：一次 blocked、一次 released 的确定性演练。
- `test_solution.py`：覆盖全门成功、失败/超时不打包、打包失败状态传播。
- `expected_output.json`：rc1 发布记录基线。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

预期 blocked 路径 `exit_code=1`、`artifact=null`、`builder_calls_while_blocked=0`；全门通过后生成两个 manifest 条目。

## 故障注入

- 将质量门设为 `failed`，或任意门设为 `timeout`。
- 让打包器返回 `MANIFEST_MISMATCH`，发布流程必须保留非零状态。
- 在真实课程项目中加入测试格式密钥或一个应拒答回归失败，观察对应门阻断。

## 对应讲义知识点

1. 版本必须以 `-rc1` 结束，对应 Release Candidate 与功能冻结。
2. `run_release` 的提前返回对应可阻断发布门。
3. 版本字段是 SemVer 承诺的机器可读入口；Release Notes/CHANGELOG 仍需人工准确编写。
4. 文件摘要与大小 manifest 支撑可复现制品和回滚定位。

## 工程边界

SHA-256 manifest 是完整性证据，不是来源真实性签名。生产发布还应绑定 Git 提交/tag、依赖锁文件、构建环境、签名/证明和独立制品存储；门脚本必须检查子进程退出码，而不只搜索 stdout 中的“PASS”。
