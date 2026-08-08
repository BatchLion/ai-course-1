# 第40课配套代码：可验证 Demo Ladder 与 fallback

本示例会真实启动离线本地 provider 子进程，由父进程实施超时。`real + timeout` 子进程会挂起，到阈值后被监督器终止并返回非零 `LIVE_TIMEOUT`；随后使用同 `case_id`、同 timeout 的 Mock 命令恢复。Mock 会在另一个子进程中真实执行，不是主进程的静态输出。

## 文件

- `starter.py`：保留命令构建、可执行 fallback 与监督逻辑 TODO。
- `solution.py`：同时充当监督器、CLI 和隐藏本地 provider worker。
- `test_solution.py`：覆盖 Mock 成功、真实超时、provider 非零失败，以及不同 cwd 的 fallback。
- `expected_output.json`：默认 showcase 的稳定 JSON 黄金输出；不写入机器依赖的绝对路径。

## 运行与测试

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
```

默认输出中，`live_timeout.status` 应为 `LIVE_TIMEOUT`、退出语义为 2；`fallback.resolvable` 与 `fallback.same_timeout` 应为 `true`；从无关临时目录执行的恢复结果应明确标注 `MOCK_SUCCESS`。对比 `expected_output.json`：

```bash
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

也可分别观察层级（第一条预期退出码 2）：

```bash
python3 solution.py --case faq-07 --provider real --timeout 0.4 --simulate timeout
python3 solution.py --case faq-07 --provider mock --timeout 0.4 --simulate success
```

## 故障注入

- `--simulate timeout`：本地 worker 真实等待 1.5 秒，监督器在设定阈值终止它。
- `--simulate failure`：worker 真实返回 3，父进程保留 `LIVE_FAILED/PROVIDER_FAILED`。
- 将 timeout 改为小于 0.05 或大于 60，触发参数契约。
- 把 fallback 脚本改成相对路径，“不同 cwd”回归测试会失败。

## 讲义对应点

1. `subprocess.run(..., timeout=...)` 是“超出预定阈值即切换”的可执行证据，不是预写的状态。
2. fallback 固定为同 case、同 timeout、Mock provider，并使用当前解释器与已解析脚本路径，对应同 Episode 证据链不断。
3. `LIVE_TIMEOUT/LIVE_FAILED` 与非零退出码仍被保留，Mock 另标 `MOCK_SUCCESS`，不把降级伪装为实时能力。
4. `evidence_ref` 绑定同 case 的冻结 Episode，供答辩后打开 Trace/质量证据。

## 重要边界

本课故意只用本地子进程，不访问真实供应商、不产生成本。在真实系统中，provider 适配器还必须有连接/读取超时、取消传播、有界重试、审计记录和秘密管理；答辩时不在台上无限重试。
