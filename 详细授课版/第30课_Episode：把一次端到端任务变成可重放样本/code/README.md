# 第30课配套代码：Episode v2 与真实 Mock Replay

本示例把任务输入、expected、实际 result、公开配置及指纹、代码/数据/Schema 版本、Trace 和产物引用冻结为 `episode.v2`。Replay 会真实调用可注入的本地 runner，再分别比较“是否复现原记录”和“是否达到任务期望”，不再返回常量真值。

## 文件

- `starter.py`：公开配置、Episode 和 Replay 三个 TODO。
- `solution.py`：严格 `public-config.v1`、安全引用、成功及 Schema 失败重放。
- `test_solution.py`：覆盖真实 runner 调用、错误结果不匹配、秘密/未知键/NaN、缺版本和路径穿越。
- `expected_output.json`：稳定 Replay 证据。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

成功样本应同时 `recorded_match=true`、`expected_match=true`；受控 Schema 错误会复现原失败，但不会被误写为达到业务期望。

## 故障注入

- 替换 runner 让它返回错误答案，两个 match 均应为 false。
- 在公开配置加入未知 `endpoint`、秘密标记或非有限 timeout，构建前即拒绝。
- 删除 code/data/config Schema 任一版本，或使用 `../` 产物引用，Episode 不得生成。

## 讲义对应点

`expected/result` 区分任务质量与运行可靠性；可注入 runner 对应离线分层 Replay；稳定 JSON 和配置指纹对应版本与配置指纹；`schema_error` 保留并重放，对应失败分类与质量分离。

本例的 Mock Replay 证明本地合同可复现，不承诺云模型响应确定；生产 Episode 仍需绑定依赖锁、模型/数据版本和受控制品存储。
