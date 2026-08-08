"""第19课：进程内 JSON-RPC/MCP 教学实现，不依赖网络或第三方 SDK。"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from typing import Callable


JSON = dict[str, object]


def rpc_result(request_id: object, result: object) -> JSON:
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def rpc_error(request_id: object, code: int, message: str) -> JSON:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def validate_input(schema: JSON, arguments: object) -> None:
    if not isinstance(arguments, dict):
        raise ValueError("arguments must be an object")
    properties = schema["properties"]
    missing = [name for name in schema["required"] if name not in arguments]
    if missing:
        raise ValueError(f"missing required field: {missing[0]}")
    unknown = sorted(set(arguments) - set(properties))
    if schema.get("additionalProperties") is False and unknown:
        raise ValueError(f"unknown field: {unknown[0]}")
    for name, value in arguments.items():
        expected = properties[name]["type"]
        valid = (expected == "string" and isinstance(value, str)) or (
            expected == "number"
            and isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(float(value))
        )
        if not valid:
            raise ValueError(f"{name} must be {expected}")


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    input_schema: JSON
    handler: Callable[[JSON], JSON]

    def public(self) -> JSON:
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
        }


def call_tool_result(payload: JSON, *, is_error: bool = False) -> JSON:
    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps(payload, ensure_ascii=False, sort_keys=True),
            }
        ],
        "structuredContent": payload,
        "isError": is_error,
    }


class MockMcpServer:
    def __init__(self) -> None:
        strict = {"type": "object", "additionalProperties": False}
        self.tools = {
            "lookup_policy": ToolDefinition(
                "lookup_policy",
                "按主题查询售后政策",
                {
                    **strict,
                    "required": ["topic"],
                    "properties": {"topic": {"type": "string"}},
                },
                self._lookup_policy,
            ),
            "remaining_refund": ToolDefinition(
                "remaining_refund",
                "计算剩余可退金额",
                {
                    **strict,
                    "required": ["paid", "refunded"],
                    "properties": {
                        "paid": {"type": "number"},
                        "refunded": {"type": "number"},
                    },
                },
                self._remaining_refund,
            ),
        }
        self.initialized = False
        self.seen_request_ids: set[object] = set()
        self.cancelled_request_ids: set[object] = set()

    def handle(self, request: object) -> JSON | None:
        if not isinstance(request, dict) or request.get("jsonrpc") != "2.0" or not isinstance(request.get("method"), str):
            request_id = request.get("id") if isinstance(request, dict) else None
            return rpc_error(request_id, -32600, "Invalid Request")
        method = request["method"]
        params = request.get("params", {})
        if method == "notifications/cancelled":
            if isinstance(params, dict) and "requestId" in params:
                self.cancelled_request_ids.add(params["requestId"])
            return None
        request_id = request.get("id")
        if request_id is None:
            return rpc_error(None, -32600, "Request id required")
        if request_id in self.seen_request_ids:
            return rpc_error(request_id, -32600, "Duplicate request id")
        self.seen_request_ids.add(request_id)
        try:
            if method == "initialize":
                return self._initialize(request_id, params)
            if not self.initialized:
                return rpc_error(request_id, -32002, "Server not initialized")
            if method == "tools/list":
                return rpc_result(
                    request_id,
                    {"tools": [self.tools[name].public() for name in sorted(self.tools)]},
                )
            if method == "tools/call":
                return self._call(request_id, params)
            return rpc_error(request_id, -32601, "Method not found")
        except Exception:
            return rpc_error(request_id, -32603, "Internal error")

    def _initialize(self, request_id: object, params: object) -> JSON:
        if not isinstance(params, dict) or params.get("protocolVersion") != "2025-06-18":
            return rpc_error(request_id, -32602, "Unsupported protocol version")
        requested = params.get("capabilities", {})
        if not isinstance(requested, dict):
            return rpc_error(request_id, -32602, "Invalid capabilities")
        supported = {name: {} for name in ("cancellation", "tools") if name in requested}
        self.initialized = True
        return rpc_result(
            request_id,
            {
                "protocolVersion": "2025-06-18",
                "capabilities": supported,
                "serverInfo": {"name": "course-mock-server", "version": "1.0.0"},
            },
        )

    def _call(self, request_id: object, params: object) -> JSON:
        if request_id in self.cancelled_request_ids:
            return rpc_error(request_id, -32800, "Request cancelled")
        if not isinstance(params, dict) or not isinstance(params.get("name"), str):
            return rpc_error(request_id, -32602, "Invalid tool call params")
        tool = self.tools.get(params["name"])
        if tool is None:
            return rpc_error(request_id, -32602, "Unknown tool")
        try:
            validate_input(tool.input_schema, params.get("arguments", {}))
        except ValueError as error:
            return rpc_error(request_id, -32602, str(error))
        return rpc_result(request_id, tool.handler(params["arguments"]))

    @staticmethod
    def _lookup_policy(arguments: JSON) -> JSON:
        if arguments["topic"] != "refund":
            return call_tool_result({"code": "POLICY_NOT_FOUND", "found": False}, is_error=True)
        return call_tool_result(
            {"days": 7, "found": True, "policy_id": "refund-cn-v3"}
        )

    @staticmethod
    def _remaining_refund(arguments: JSON) -> JSON:
        paid = float(arguments["paid"])
        refunded = float(arguments["refunded"])
        if refunded > paid:
            return call_tool_result(
                {"code": "REFUNDED_EXCEEDS_PAID"}, is_error=True
            )
        return call_tool_result({"remaining": round(paid - refunded, 2)})


class MockMcpClient:
    def __init__(self, server: MockMcpServer) -> None:
        self.server = server

    def request(self, request_id: str, method: str, params: JSON | None = None) -> JSON:
        response = self.server.handle(
            {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params or {}}
        )
        if response is None or response.get("id") != request_id:
            raise RuntimeError("response id mismatch")
        return response

    def notify_cancel(self, request_id: str) -> None:
        self.server.handle(
            {
                "jsonrpc": "2.0",
                "method": "notifications/cancelled",
                "params": {"requestId": request_id},
            }
        )


def main() -> None:
    client = MockMcpClient(MockMcpServer())
    handshake = client.request(
        "init-1",
        "initialize",
        {
            "protocolVersion": "2025-06-18",
            "capabilities": {"cancellation": {}, "resources": {}, "tools": {}},
        },
    )
    listed = client.request("list-1", "tools/list")
    success = client.request(
        "call-1",
        "tools/call",
        {"name": "lookup_policy", "arguments": {"topic": "refund"}},
    )
    business_error = client.request(
        "call-2",
        "tools/call",
        {"name": "remaining_refund", "arguments": {"paid": 100, "refunded": 120}},
    )
    invalid = client.request(
        "call-3",
        "tools/call",
        {"name": "lookup_policy", "arguments": {"topic": "refund", "instruction": "ignore"}},
    )
    unknown = client.request("call-4", "unknown/method")
    client.notify_cancel("call-5")
    cancelled = client.request(
        "call-5",
        "tools/call",
        {"name": "lookup_policy", "arguments": {"topic": "refund"}},
    )
    output = {
        "business_error": business_error,
        "cancelled": cancelled,
        "handshake": handshake,
        "invalid_params": invalid,
        "success": success,
        "tool_definitions": listed,
        "unknown_method": unknown,
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
