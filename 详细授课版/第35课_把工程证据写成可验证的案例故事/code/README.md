# 第35课配套代码：Evidence Map 与真实案例卡

本示例不是检查文案是否“好听”，而是检查每张案例卡能否回到版本化证据：项目状态必须来自固定枚举，上游与个人贡献必须声明，证据只能使用包内安全相对路径，带数字的主张必须给出可解析引用。

## 文件

- `starter.py`：安全路径与项目证据检查骨架。
- `solution.py`：一个合格案例和一个含六类问题的故障案例。
- `test_solution.py`：覆盖完整项目、缺上游/断链、绝对路径/路径穿越和无证据数字。
- `expected_output.json`：可核验错误清单。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

预期合格项目零错误；故障项目精确返回 slug、字段或引用，便于作者修复而不是只看到“校验失败”。

## 故障注入

- 加入“准确率提升50%”但不填 `evidence_ref`。
- 把状态写成含糊的 `production-ready-ish`。
- 使用 `/workspace/...`、`../secret.txt` 或不存在的引用。
- 把项目 `evidence_version` 与制品 version 改成不同值。

## 对应讲义知识点

1. 项目卡字段体现“读者任务与最小信息架构”。
2. 状态、上游、贡献、限制和证据共同支撑“案例叙事五段式”。
3. `validate_projects` 是 Evidence Map 的自动化门。
4. 无证据数字、绝对路径和错误版本被阻断，对应“真实性与贡献边界”。

## 边界与扩展

示例使用内存中的文件清单以保证离线稳定。生产构建应遍历真实仓库，并额外拒绝符号链接、校验摘要、检查 HTML/Markdown 链接图以及对 Evidence Map 与发布版本进行绑定。
