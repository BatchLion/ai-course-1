"""A classroom-sized JSON-RPC protocol inspired by MCP concepts.

This is intentionally labelled MCP-lite: it teaches capability discovery,
client/server boundaries, and trust checks without claiming wire compatibility.
It omits real transports, initialization negotiation, authentication, cancellation,
standard content results, and server provenance. ``PermissionContext`` represents
a trusted identity injected by the host; it must never be accepted from a request.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any

from .tools import PermissionContext, ToolRegistry


@dataclass(frozen=True)
class TrustPolicy:
    allowed_tools: frozenset[str]
    max_payload_bytes: int = 4096


class MCPServerLite:
    def __init__(self, registry: ToolRegistry, policy: TrustPolicy) -> None:
        self.registry = registry
        self.policy = policy

    def handle(self, message: str, permission: PermissionContext) -> str:
        if len(message.encode("utf-8")) > self.policy.max_payload_bytes:
            return self._error(None, -32001, "payload too large")
        try:
            request = json.loads(message)
            request_id = request.get("id")
            method = request["method"]
            params = request.get("params", {})
            if request.get("jsonrpc") != "2.0":
                raise ValueError("jsonrpc must be 2.0")
            if method == "tools/list":
                visible = [schema for schema in self.registry.schemas(permission) if schema["name"] in self.policy.allowed_tools]
                return self._result(request_id, {"tools": visible})
            if method == "tools/call":
                name = params["name"]
                if name not in self.policy.allowed_tools:
                    raise PermissionError("tool is outside server trust policy")
                result = self.registry.call(
                    name,
                    params.get("arguments", {}),
                    permission=permission,
                )
                return self._result(request_id, result)
            return self._error(request_id, -32601, "method not found")
        except PermissionError:
            return self._error(locals().get("request_id"), -32003, "permission denied")
        except (KeyError, TypeError, ValueError):
            return self._error(locals().get("request_id"), -32602, "invalid request or parameters")
        except Exception:
            return self._error(locals().get("request_id"), -32603, "internal error")

    @staticmethod
    def _result(request_id: Any, result: Any) -> str:
        return json.dumps(
            {"jsonrpc": "2.0", "id": request_id, "result": result},
            ensure_ascii=False,
        )

    @staticmethod
    def _error(request_id: Any, code: int, message: str) -> str:
        return json.dumps(
            {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": code, "message": message},
            },
            ensure_ascii=False,
        )


class MCPClientLite:
    def __init__(self, server: MCPServerLite, permission: PermissionContext) -> None:
        self.server = server
        self.permission = permission
        self._counter = 0

    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self._counter += 1
        payload = json.dumps(
            {
                "jsonrpc": "2.0",
                "id": self._counter,
                "method": method,
                "params": params or {},
            },
            ensure_ascii=False,
        )
        return json.loads(self.server.handle(payload, self.permission))
