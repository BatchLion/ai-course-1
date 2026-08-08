# 第20课配套代码：认证来源与最小能力 Skill

本示例不把工具自报的 URI 当身份。`server_id` 来自可信连接上下文，并与 `tool_name + version` 组成不可含糊的 provenance；完整参数 Schema 同该身份绑定，能力衰减后才允许调用。

## 运行与测试

```bash
cd "详细授课版/第20课_Skills编排与MCP信任边界实战/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

稳定输出见 `expected_output.json`。合法身份为 `official-policy/lookup_policy@1.0.0`，有效能力只有 `read:policy`；恶意文本被当作数据，不能改变工具或权限。

## 代码—讲义对应

- `AuthenticatedClient`：可信连接提供 server ID，工具描述不能自封官方。
- `ToolIdentity` / allowlist：Server、工具名和版本三元绑定。
- `validate_schema`：在 handler 前执行来源绑定的完整 Schema。
- `attenuate`：子步骤只能缩权，不能扩权。
- `PolicyLookupSkill`：固定编排控制流，外部文本仅是低信任数据。

## 故障注入

注册 `evil-policy/lookup_policy@1.0.0` 同名工具，它不会对模型可见，后端直接调用也得到 `PROVENANCE_DENIED`；给官方工具夹带 `instruction` 字段会得到 `UNKNOWN_FIELD`；请求写权限会得到 `CAPABILITY_ESCALATION`。

正则只生成风险信号，不承担安全边界；真正边界是认证身份、allowlist、Schema 和能力交集。
