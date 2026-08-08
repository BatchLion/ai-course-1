"""第37课：显式 Registry、统一 Result 与低敏故障隔离。"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class Result:
    module: str
    status: str
    data: dict[str, Any] | None
    citations: list[str]
    trace_id: str
    error_code: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ModuleError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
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
            return Result(name, "error", None, [], trace_id, "UNKNOWN_MODULE")
        try:
            data, citations = self._adapters[name](payload)
            if not isinstance(data, dict) or not isinstance(citations, list):
                raise TypeError("adapter_contract_violation")
            return Result(name, "success", data, list(citations), trace_id)
        except ModuleError as exc:
            return Result(name, "error", None, [], trace_id, exc.code)
        except Exception:
            # 最后一道隔离边界：不复制底层异常消息或连接串。
            return Result(name, "error", None, [], trace_id, "MODULE_FAILED")


def rag_adapter(payload: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    if payload.get("force_error"):
        raise ModuleError("RAG_NO_EVIDENCE")
    return {"answer": "退款期限为七天"}, ["policy.md#refund"]


def agent_adapter(payload: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    if payload.get("force_error"):
        raise ModuleError("AGENT_POLICY_DENIED")
    return {"final_state": "answered", "steps": 2}, ["trace/agent-01.json"]


def chatbi_adapter(payload: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    if payload.get("force_error"):
        raise FileNotFoundError("sqlite:///workspace/private.db?token=TEST_SECRET_DO_NOT_USE")
    return {"columns": ["month", "revenue"], "rows": [["2026-07", 120]]}, ["sql/report-01.sql"]


def build_registry() -> ModuleRegistry:
    registry = ModuleRegistry()
    registry.register("rag", rag_adapter)
    registry.register("agent", agent_adapter)
    registry.register("chatbi", chatbi_adapter)
    return registry


def main() -> None:
    registry = build_registry()
    successes = [
        registry.invoke(name, {"query": "demo"}, trace_id=f"trace-{name}-ok").to_dict()
        for name in registry.capabilities()
    ]
    failures = [
        registry.invoke(name, {"force_error": True}, trace_id=f"trace-{name}-fail").to_dict()
        for name in registry.capabilities()
    ]
    serialized = json.dumps(failures, ensure_ascii=False, sort_keys=True)
    output = {
        "capabilities": registry.capabilities(),
        "failure_codes": {item["module"]: item["error_code"] for item in failures},
        "failures_are_isolated": all(item["status"] == "error" for item in failures),
        "lesson": 37,
        "secret_absent": "TEST_SECRET_DO_NOT_USE" not in serialized and "/workspace" not in serialized,
        "success_contract": all(item["status"] == "success" and isinstance(item["citations"], list) and item["trace_id"] for item in successes),
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
