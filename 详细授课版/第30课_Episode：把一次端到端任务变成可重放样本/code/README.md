# 第30课配套代码：可校验、可重放的 Episode

本示例把一次端到端任务冻结为 `episode.v1`：任务输入、公开配置指纹、数据版本、状态、结果和 Trace 关联键都能校验。它只使用标准库和本地 Mock，不调用模型或远程数据库。

## 文件

- `starter.py`：稳定序列化、指纹和 Episode 构造的练习骨架。
- `solution.py`：拒绝秘密/NaN/非 JSON 类型，构造并离线重放成功与失败 Episode。
- `test_solution.py`：覆盖成功重放、非法配置失败、失败样本不得被过滤。
- `expected_output.json`：稳定 stdout 基线。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

预期 3 项测试通过并出现 `OUTPUT_OK`。输出会证明键顺序不改变指纹、timeout 改变指纹，以及 `schema_error` 可被重放。

## 故障注入

- 把公开配置的 `temperature` 改成 `float("nan")`，应收到 `non_finite_number`。
- 加入 `api_key` 或 `password` 字段，应在生成指纹前被拒绝。
- 把结果状态改为 `schema_error`，确认样本仍保留且可通过 Mock 重放。

## 对应讲义知识点

1. `build_episode` 对应“Episode 任务封装”。
2. `canonical_json/config_fingerprint` 对应“版本与配置指纹”。
3. `replay_episode(provider="mock")` 对应“分层 Replay”的离线层。
4. 状态枚举和失败保留对应“失败分类与质量分离”。

## 工程边界

相同指纹只说明在本示例定义的 Python/JSON 规范下公开配置相同，不等于模型服务、数据或依赖完全相同；因此 Episode 还显式携带 `data_version`、Schema 版本和 Trace 关联键。
