# 第38课配套代码：真实 RC 发布门

本示例不再接收调用方预填的“全部通过”。`run_release` 只接收 GateSpec 并在内部调用 `run_gate`；`run_gate` 用固定参数数组执行真实本地子进程并实施 timeout，命令不存在也按 `unavailable/127` 关闭失败。doctor、tests、quality、security、secrets、links 六门缺一不可。全部通过后，打包器还会检查安全路径、秘密、非空内容、manifest 摘要和 tag/version 绑定。

## 文件

- `starter.py`：真实 Gate、必需门清单和安全打包 TODO。
- `solution.py`：真实成功/失败/超时、缺门阻断与 rc1 manifest。
- `test_solution.py`：覆盖本地退出码/超时/命令不存在、缺门零打包、安全路径/秘密/tag 和通过真实本地门后发布。
- `expected_output.json`：稳定发布证据。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

质量门真实返回非零时 builder 调用数为 0；本地慢门真实触发 timeout；命令不存在时关闭失败；六门在 `run_release` 内全部真实执行通过后，才生成与 tag 绑定的两条 manifest。

## 故障注入

- 删除 links 门，即使其余门都 passed 也必须阻断。
- 本地子进程睡眠超过阈值，得到 timeout/124。
- 加入 `../`、`.env`、缓存文件或测试秘密，package_release 拒绝。
- tag 与 `v1.0.0-rc1` 不一致，禁止生成制品。

## 讲义对应点

固定参数列表避免 shell 拼接；真实 timeout 和退出码形成阻断证据；必需门集合防止“忘跑安全门”；manifest 与版本/tag 绑定支持制品复验和回滚。

SHA-256 只证明字节完整性，不是来源签名。正式发布还需受保护 tag、依赖锁、构建证明、签名和独立制品存储。
