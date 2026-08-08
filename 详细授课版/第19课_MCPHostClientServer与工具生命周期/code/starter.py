"""第19课练习起点：完成进程内 JSON-RPC/MCP 路由。"""


def rpc_result(request_id: object, result: object) -> dict[str, object]:
    # TODO: 返回 jsonrpc=2.0、原 request id 和 result。
    raise NotImplementedError


def rpc_error(request_id: object, code: int, message: str) -> dict[str, object]:
    # TODO: 返回安全、稳定且不泄露栈的 JSON-RPC error。
    raise NotImplementedError


def validate_input(schema: dict[str, object], arguments: object) -> None:
    # TODO: required/type/additionalProperties=false，并拒绝非有限数。
    raise NotImplementedError


class MockMcpServer:
    def handle(self, request: object) -> dict[str, object] | None:
        # TODO: initialize -> tools/list -> tools/call，并处理未知方法、业务错误和取消。
        raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成 JSON-RPC envelope、完整 inputSchema、CallToolResult 和安全错误")
