# 第39课配套代码：最终制品清单与文档闭环

本示例在临时目录中构造一个最小最终包，生成 `final-manifest.v1`，然后复核每个条目是根目录内的安全普通文件、存在、非空、无符号链接，并且大小与 SHA-256 未变化。它随后篡改安全报告，证明门会阻断。

## 文件

- `starter.py`：路径、manifest 构建与最终复核 TODO。
- `solution.py`：真实临时文件、摘要校验、内容变化和路径穿越故障注入。
- `test_solution.py`：覆盖未修改成功、内容变化、符号链接和 `..`。
- `expected_output.json`：稳定 FINAL_OK/阻断摘要。

## 运行与验证

```bash
python3 solution.py
python3 -m unittest -q test_solution.py
python3 -c 'import json,subprocess; assert json.loads(subprocess.check_output(["python3","solution.py"])) == json.load(open("expected_output.json")); print("OUTPUT_OK")'
```

初始包应为 `FINAL_OK`；修改安全报告后出现摘要/大小不匹配；`../outside.txt` 被判定为不安全路径。

## 故障注入

- 修改、清空或删除 manifest 中的文件。
- 用符号链接替换安全报告，或让任一父目录成为符号链接。
- 在 manifest 中加入绝对路径、反斜杠或 `..`。
- 复制旧 manifest 到新版本，观察版本/摘要绑定问题。

## 对应讲义知识点

1. 本课代码位于功能冻结后的验收阶段，不增加业务功能。
2. README、安全报告等条目体现面向读者任务的文档 DoD。
3. `validate_manifest` 把“存在、非空、安全路径、摘要一致”变成可执行 Definition of Done。
4. manifest 与版本字段形成可审计最终制品清单。

## 重要边界

摘要只能证明“与生成 manifest 时的字节一致”，不是数字签名，也不能证明内容真实正确。正式交付还应将 manifest 绑定到受保护 tag/发布证明，并由非作者按 README 在干净环境复验五类读者任务。
