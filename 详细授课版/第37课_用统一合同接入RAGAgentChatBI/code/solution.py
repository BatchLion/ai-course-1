"""第37课：统一 Result、显式 Registry 与封闭错误码。"""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable


class ErrorCode(str, Enum):
    AGENT_POLICY_DENIED = "AGENT_POLICY_DENIED"
    MODULE_FAILED = "MODULE_FAILED"
    RAG_NO_EVIDENCE = "RAG_NO_EVIDENCE"
    UNKNOWN_MODULE = "UNKNOWN_MODULE"


def closed_error_code(value: Any) -> ErrorCode:
    try:
        return ErrorCode(value)
    except (TypeError, ValueError):
        return ErrorCode.MODULE_FAILED


@dataclass(frozen=True)
class Result:
    module: str
    status: str
    data: dict[str, Any] | None
    citations: list[str]
    trace_id: str
    error_code: ErrorCode | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "citations": list(self.citations),
            "data": self.data,
            "error_code": self.error_code.value if self.error_code else None,
            "module": self.module,
            "status": self.status,
            "trace_id": self.trace_id,
        }


class ModuleError(Exception):
    def __init__(self, code: ErrorCode | str) -> None:
        super().__init__("module execution failed")
        self.code = code


Adapter = Callable[[dict[str, Any]], tuple[dict[str, Any], list[str]]]


class ModuleRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, Adapter] = {}

    def register(self, name: str, adapter: Adapter) -> None:
        if not name or name in self._adapters:
            raise ValueError(f"duplicate_or_empty_module:{name}")
        self._adapters[name] = adapter

    def capabilities(self) -> list[str]:
        return sorted(self._adapters)

    def invoke(self, name: str, payload: dict[str, Any], *, trace_id: str) -> Result:
        if name not in self._adapters:
            return Result(name, "error", None, [], trace_id, ErrorCode.UNKNOWN_MODULE)
        try:
            data, citations = self._adapters[name](payload)
            if not isinstance(data, dict) or not isinstance(citations, list) or not all(isinstance(item, str) for item in citations):
                raise TypeError("adapter_contract_violation")
            return Result(name, "success", data, list(citations), trace_id)
        except ModuleError as exc:
            return Result(name, "error", None, [], trace_id, closed_error_code(exc.code))
        except Exception:
            return Result(name, "error", None, [], trace_id, ErrorCode.MODULE_FAILED)


def rag_adapter(payload: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    if payload.get("force_error"):
        raise ModuleError(ErrorCode.RAG_NO_EVIDENCE)
    return {"answer": "退款期限为七天"}, ["policy.md#refund"]


def agent_adapter(payload: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    if payload.get("force_error"):
        raise ModuleError(ErrorCode.AGENT_POLICY_DENIED)
    return {"final_state": "answered", "steps": 2}, ["trace/agent-01.json"]


def chatbi_adapter(payload: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    if payload.get("force_error"):
        raise FileNotFoundError("private connection details")
    return {"columns": ["month", "revenue"], "rows": [["2026-07", 120]]}, ["sql/report-01.sql"]


def build_registry() -> ModuleRegistry:
    registry = ModuleRegistry()
    registry.register("agent", agent_adapter)
    registry.register("chatbi", chatbi_adapter)
    registry.register("rag", rag_adapter)
    return registry


def main() -> None:
    registry = build_registry()
    successes = [registry.invoke(name, {}, trace_id=f"trace-{name}-ok").to_dict() for name in registry.capabilities()]
    failures = [registry.invoke(name, {"force_error": True}, trace_id=f"trace-{name}-fail").to_dict() for name in registry.capabilities()]

    unsafe = ModuleRegistry()

    def unsafe_adapter(payload: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
        raise ModuleError("TEST_SECRET_DO_NOT_USE")

    unsafe.register("unsafe", unsafe_adapter)
    sanitized = unsafe.invoke("unsafe", {}, trace_id="trace-unsafe-01").to_dict()
    output = {
        "capabilities": registry.capabilities(),
        "failure_codes": {item["module"]: item["error_code"] for item in failures},
        "invalid_error_code_sanitized": sanitized["error_code"] == "MODULE_FAILED" and "TEST_SECRET_DO_NOT_USE" not in json.dumps(sanitized),
        "lesson": 37,
        "success_contract": all(item["status"] == "success" and isinstance(item["citations"], list) and item["trace_id"] for item in successes),
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
