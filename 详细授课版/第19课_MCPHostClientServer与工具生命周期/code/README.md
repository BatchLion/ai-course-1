# 第19课配套代码：MCP 生命周期 Mock

该示例不用网络和 SDK，在一个进程内明确 Host/Client/Server 责任：先初始化与能力协商，再发现工具、调用、取消，最后在无在途请求时关闭。它演示协议语义，不冒充真实 MCP 传输实现。

## 运行与测试

```bash
cd "详细授课版/第19课_MCPHostClientServer与工具生命周期/code"
python3 solution.py
python3 -m unittest -q test_solution.py
```

预期输出见 `expected_output.json`，协商结果只包含双方共同支持的 `cancellation` 和 `tools`；客户端最终状态为 `closed`。

## 代码—讲义对应

- `MockMcpServer.initialize`：协议版本和 capability 协商。
- `list_tools`：发现稳定工具契约。
- `call_tool`：唯一请求 ID、字段校验、结构化内容与取消。
- `MockMcpClient`：Host 侧生命周期与连接状态约束。

## 故障注入

在 initialize 前调用 `list_tools`；复用 `req-001`；请求不存在的工具；或把 `cancelled=True`。分别观察 `NOT_INITIALIZED`、`DUPLICATE_REQUEST_ID`、`TOOL_NOT_FOUND` 和 `REQUEST_CANCELLED`。

真实部署还需传输层超时、鉴权和进程隔离；这些不在本地 Mock 的能力声明内。
