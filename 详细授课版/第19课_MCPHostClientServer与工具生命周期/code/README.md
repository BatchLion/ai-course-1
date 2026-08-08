# 第19课配套代码：进程内 JSON-RPC/MCP

本目录不用网络和第三方 SDK，但保留真实教学边界：JSON-RPC 2.0 envelope、请求 ID、初始化、完整 `inputSchema`、`tools/list`、`tools/call`、MCP 风格 `content/structuredContent/isError`、协议错误、业务拒绝和取消。

## 运行与测试

```bash
cd "详细授课版/第19课_MCPHostClientServer与工具生命周期/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

输出与 `expected_output.json` 等价。所有响应保留原请求 ID；非法参数返回 `-32602`，未知方法返回 `-32601`，取消返回 `-32800`，工具业务拒绝使用 `isError=true` 而不是伪装成协议故障。

## 代码—讲义对应

- `rpc_result/rpc_error`：JSON-RPC envelope 和请求关联。
- `ToolDefinition.public`：完整工具名、描述与 `inputSchema`。
- `MockMcpServer.handle`：initialize、发现、调用和安全错误路由。
- `call_tool_result`：MCP 风格文本内容与结构化内容并存。
- `MockMcpClient`：验证 response ID 并发送取消通知。

## 故障注入

尝试额外字段、未知方法、未知工具、重复 ID、业务超额退款和已取消请求。测试证明协议错误与业务错误分层，错误响应不含栈、本机路径或内部异常文本。

它仍是进程内教学实现，不声称覆盖真实传输、并发取消或生产鉴权；这些应由正式 MCP SDK 和安全工具中心承担。
