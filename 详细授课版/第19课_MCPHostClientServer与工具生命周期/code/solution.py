"""第19课：用进程内 Mock 演示 MCP 初始化、发现、调用、取消和关闭。"""

from __future__ import annotations

import json
from dataclasses import dataclass


class ProtocolError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    required: tuple[str, ...]


class MockMcpServer:
    def __init__(self) -> None:
        self.capabilities = {"cancellation", "tools"}
        self.initialized = False
        self.active_requests: set[str] = set()
        self.seen_requests: set[str] = set()
        self.tools = {
            "lookup_policy": Tool("lookup_policy", "按主题查询售后政策", ("topic",)),
            "remaining_refund": Tool("remaining_refund", "计算剩余可退金额", ("paid", "refunded")),
        }

    def initialize(self, protocol_version: str, requested: set[str]) -> dict[str, object]:
        if protocol_version != "2025-06-18":
            raise ProtocolError("UNSUPPORTED_VERSION", protocol_version)
        self.initialized = True
        return {
            "capabilities": sorted(self.capabilities.intersection(requested)),
            "protocol_version": protocol_version,
            "server_name": "course-mock-server",
        }

    def list_tools(self) -> list[dict[str, object]]:
        if not self.initialized:
            raise ProtocolError("NOT_INITIALIZED", "initialize must happen before discovery")
        return [
            {"description": tool.description, "name": tool.name, "required": list(tool.required)}
            for tool in sorted(self.tools.values(), key=lambda item: item.name)
        ]

    def call_tool(self, request_id: str, name: str, args: dict[str, object], *, cancelled: bool = False) -> dict[str, object]:
        if not self.initialized:
            raise ProtocolError("NOT_INITIALIZED", "initialize must happen before calls")
        if request_id in self.seen_requests:
            raise ProtocolError("DUPLICATE_REQUEST_ID", request_id)
        self.seen_requests.add(request_id)
        self.active_requests.add(request_id)
        try:
            if cancelled:
                raise ProtocolError("REQUEST_CANCELLED", request_id)
            tool = self.tools.get(name)
            if tool is None:
                raise ProtocolError("TOOL_NOT_FOUND", name)
            missing = [field for field in tool.required if field not in args]
            if missing:
                raise ProtocolError("INVALID_PARAMS", ",".join(missing))
            if name == "lookup_policy":
                topic = str(args["topic"])
                policies = {"refund": {"days": 7, "policy_id": "refund-cn-v3"}}
                if topic not in policies:
                    return {"content": [], "is_error": False, "structured": {"found": False}}
                return {"content": [f"普通订单可在{policies[topic]['days']}天内申请退款"], "is_error": False, "structured": policies[topic]}
            remaining = round(float(args["paid"]) - float(args["refunded"]), 2)
            return {"content": [str(remaining)], "is_error": False, "structured": {"remaining": remaining}}
        finally:
            self.active_requests.discard(request_id)


class MockMcpClient:
    def __init__(self, server: MockMcpServer) -> None:
        self.server = server
        self.state = "new"
        self.negotiated: set[str] = set()
        self.events: list[str] = []

    def connect(self, requested: set[str]) -> dict[str, object]:
        if self.state != "new":
            raise ProtocolError("INVALID_STATE", self.state)
        response = self.server.initialize("2025-06-18", requested)
        self.negotiated = set(response["capabilities"])
        self.state = "ready"
        self.events.extend(["initialize", "ready"])
        return response

    def list_tools(self) -> list[dict[str, object]]:
        self._require_ready()
        self.events.append("tools/list")
        return self.server.list_tools()

    def call(self, request_id: str, name: str, args: dict[str, object], *, cancelled: bool = False) -> dict[str, object]:
        self._require_ready()
        self.events.append("tools/call")
        return self.server.call_tool(request_id, name, args, cancelled=cancelled)

    def close(self) -> None:
        self._require_ready()
        if self.server.active_requests:
            raise ProtocolError("REQUESTS_IN_FLIGHT", "cannot close")
        self.state = "closed"
        self.events.append("closed")

    def _require_ready(self) -> None:
        if self.state != "ready":
            raise ProtocolError("CLIENT_NOT_READY", self.state)


def main() -> None:
    server = MockMcpServer()
    client = MockMcpClient(server)
    handshake = client.connect({"cancellation", "resources", "tools"})
    tools = client.list_tools()
    result = client.call("req-001", "lookup_policy", {"topic": "refund"})
    try:
        client.call("req-002", "lookup_policy", {"topic": "refund"}, cancelled=True)
    except ProtocolError as error:
        cancellation_code = error.code
    client.close()
    output = {
        "cancellation_code": cancellation_code,
        "client_events": client.events,
        "client_state": client.state,
        "handshake": handshake,
        "result": result,
        "tool_names": [tool["name"] for tool in tools],
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
