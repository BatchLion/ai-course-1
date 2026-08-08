# 第40课配套代码：答辩 Demo Ladder 与 fallback

本示例把现场演示的切换规则写成可测试代码。真实 provider 超时或失败会保留 `LIVE_TIMEOUT/LIVE_FAILED` 和非零退出码，同时给出同 `case_id`、同 timeout 的安全 Mock 命令；程序不会自动把 fallback 冒充为真实成功。

## 文件

- `starter.py`：fallback 命令与运行状态 TODO。
- `solution.py`：默认演示真实超时→同 Episode Mock 恢复，并提供可选 CLI。
- `test_solution.py`：覆盖 Mock 成功披露、真实超时、参数边界与真实失败不掩盖。
- `expected_output.json`：答辩演示的固定证据摘要。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

还可以分别演示两个层级：

```bash
python3 solution.py --case faq-07 --provider real --timeout 10 --simulate timeout
python3 solution.py --case faq-07 --provider mock --timeout 10 --simulate success
```

第一条明确返回退出码 2；第二条明确标注 `MOCK_SUCCESS`。所有 provider 都是本地模拟，不访问网络，也不实际等待十秒。

## 故障注入

- `--simulate timeout`：触发预设切换阈值。
- `--simulate failure`：保留真实失败与非零退出码。
- `--timeout 0`：返回参数错误，避免无限或无效等待。
- 修改 fallback 的 `case_id`，同 Episode 测试应失败。

## 对应讲义知识点

1. 默认 showcase 只展示两条最强工程证据，对应“八分钟证据叙事”。
2. `run_demo/fallback_command`：Demo Ladder 与预设故障切换。
3. `evidence_ref` 让演示主张回连冻结 Episode，可进一步用于简历数字复核。
4. 状态标签和非零退出码体现诚实归因：未知/失败不冒充当前能力。

## 答辩使用方式

课前把真实输入、Mock Episode、Trace 与质量报告冻结为同一 `case_id`。现场超过阈值立即说明“真实 provider 超时，现切到同任务 Mock”，复制建议命令恢复叙事；答辩后再基于 Trace 排障，不在台上无限重试。
