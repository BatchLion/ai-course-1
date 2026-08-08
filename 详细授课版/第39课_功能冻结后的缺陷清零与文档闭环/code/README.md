# 第39课配套代码：功能冻结后的文档闭环

本示例不只检查“manifest 里列出的文件是否存在”，还把最终包的 Definition of Done 变成可执行契约：六个必需文档/证据角色各有固定相对路径，包内不得有未列文件、秘密、个人路径、环境文件、缓存、符号链接或断链，且文件大小与 SHA-256 必须与清单一致。

## 文件

- `starter.py`：保留必需角色/路径契约，由学员实现 TODO。
- `solution.py`：真实创建临时文档包，构建并复核 `final-manifest.v2`。
- `test_solution.py`：覆盖完整包、缺角色、秘密/缓存、内容变化和断链。
- `expected_output.json`：`solution.py` 的稳定黄金输出，用于离线比对。

## 运行与测试

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
```

预期 `initial_status` 为 `FINAL_OK`，并有 6 个 manifest 条目。移除安全证据角色后，同时报告 `missing_role` 和实际文件未列入；注入缓存后，同时报告禁止缓存与未列文件。还可用下列命令对比黄金文件：

```bash
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

## 故障注入

- 从 manifest 删除 `security_evidence`，证明“文件还在”不能代替角色完整性。
- 添加 `.env`、`__pycache__` 或未列文件，证明压缩成功不等于可交付。
- 在文档中放入测试秘密或个人文件 URL，触发内容扫描。
- 修改 README 中的相对链接，同时看到断链与摘要不一致。

## 讲义对应点

1. “面向读者任务的文档分层”落在 runbook、架构、运维、限制、质量证据和安全证据六个必需角色。
2. “可执行 DoD”由 `validate_manifest` 的角色、路径、完整性、隐私和链接检查实现。
3. “最终制品可审计”由版本、每文件大小与 SHA-256 实现；摘要是一致性证据，不是来源签名。
4. 工作坊中的“非作者干净环境验收”应在解压后再执行同一检查器，不依赖作者本机缓存。

## 重要边界

示例只检查包内文件和本地相对链接，不访问网络。外部资料应在发布流程中另做可用性和归档检查；manifest 还应在真实仓库中绑定受保护 tag。
