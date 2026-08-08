# 第20课配套代码：Skills 与 MCP 信任边界

本示例故意把 prompt injection 放进工单文本。技能只把它当不可信数据并做风险标记，真正控制流由本地确定性编排决定：固定选择有来源证明的只读工具，再把 Host 权限衰减到本次调用所需最小集合。

## 运行与测试

```bash
cd "详细授课版/第20课_Skills编排与MCP信任边界实战/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

预期输出见 `expected_output.json`：恶意片段被识别但未执行；有效权限只有 `read:policy`，工具 provenance 为课程官方白名单 URI。

## 代码—讲义对应

- `contains_untrusted_instruction`：数据—指令分离的可观测风险信号。
- `ToolSpec.provenance` / allowlist：工具来源验证。
- `attenuate`：子调用不能获得父调用没有的能力。
- `PolicyLookupSkill.run`：Skill 作为确定性编排，而非自由文本授权器。

## 故障注入

尝试申请 `write:refund` 会得到 `CAPABILITY_ESCALATION`；直接调用来源为 `external://unknown` 的工具会得到 `UNTRUSTED_PROVENANCE`；从 Host 删除 `read:policy` 会使调用在工具执行前失败。

正则只能作为教学用风险信号，不是完整注入防护；真正安全性来自不可越过的授权和隔离边界。
