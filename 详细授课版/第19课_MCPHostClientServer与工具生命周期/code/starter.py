"""第19课练习起点：实现最小 MCP 生命周期 Mock。"""


class ProtocolError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class MockMcpServer:
    def initialize(self, protocol_version: str, requested: set[str]) -> dict:
        # TODO: 协商共同 capability，拒绝不支持的协议版本。
        raise NotImplementedError

    def list_tools(self) -> list[dict]:
        # TODO: 未 initialize 时返回 NOT_INITIALIZED。
        raise NotImplementedError

    def call_tool(self, request_id: str, name: str, args: dict, *, cancelled: bool = False) -> dict:
        # TODO: 校验工具、参数、取消状态和 request_id 唯一性。
        raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成初始化、发现、调用、取消、关闭五阶段后再运行")
