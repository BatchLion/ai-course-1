"""Tool registry with narrow schemas, validation, and least-privilege context."""

from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any, Callable


class ToolValidationError(ValueError):
    pass


@dataclass(frozen=True)
class PermissionContext:
    scopes: frozenset[str]
    actor: str = "student"


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    schema: dict[str, type]
    required_scope: str
    handler: Callable[..., dict[str, Any]]

    def public_schema(self) -> dict[str, Any]:
        type_names = {str: "string", float: "number", int: "integer", bool: "boolean"}
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    key: {"type": type_names.get(python_type, "string")}
                    for key, python_type in self.schema.items()
                },
                "required": list(self.schema),
                "additionalProperties": False,
            },
        }


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, ToolSpec] = {}

    def register(self, spec: ToolSpec) -> None:
        if spec.name in self._tools:
            raise ValueError(f"duplicate tool: {spec.name}")
        self._tools[spec.name] = spec

    def schemas(self, permission: PermissionContext | None = None) -> list[dict[str, Any]]:
        return [
            tool.public_schema()
            for tool in self._tools.values()
            if permission is None or tool.required_scope in permission.scopes
        ]

    def call(
        self,
        name: str,
        arguments: dict[str, Any],
        *,
        permission: PermissionContext,
    ) -> dict[str, Any]:
        if name not in self._tools:
            raise ToolValidationError(f"unknown tool: {name}")
        spec = self._tools[name]
        if spec.required_scope not in permission.scopes:
            raise PermissionError(f"missing scope: {spec.required_scope}")
        unknown = set(arguments) - set(spec.schema)
        missing = set(spec.schema) - set(arguments)
        if unknown:
            raise ToolValidationError(f"unknown arguments: {sorted(unknown)}")
        if missing:
            raise ToolValidationError(f"missing arguments: {sorted(missing)}")
        for key, expected_type in spec.schema.items():
            value = arguments[key]
            numeric_match = expected_type is float and isinstance(value, (int, float)) and not isinstance(value, bool)
            exact_match = expected_type is not float and isinstance(value, expected_type)
            if expected_type is int and isinstance(value, bool):
                exact_match = False
            if not (numeric_match or exact_match):
                raise ToolValidationError(f"{key} must be {expected_type.__name__}")
        return spec.handler(**arguments)


class CommerceData:
    def __init__(self) -> None:
        self.products = {
            "SKU-001": {"name": "便携键盘", "price": 299.0, "stock": 12},
            "SKU-002": {"name": "静音鼠标", "price": 159.0, "stock": 0},
        }

    def product(self, sku: str) -> dict[str, Any]:
        return self.products.get(sku, {"error": "not_found", "sku": sku})

    def shipping(self, city: str, subtotal: float) -> dict[str, Any]:
        fee = 0.0 if subtotal >= 99 else 10.0
        if city in {"拉萨", "乌鲁木齐"}:
            fee += 15.0
        return {"city": city, "subtotal": subtotal, "shipping_fee": fee}


def commerce_registry() -> ToolRegistry:
    data = CommerceData()
    registry = ToolRegistry()
    registry.register(
        ToolSpec(
            name="get_product",
            description="按 SKU 查询商品和可售库存。",
            schema={"sku": str},
            required_scope="catalog:read",
            handler=data.product,
        )
    )
    registry.register(
        ToolSpec(
            name="quote_shipping",
            description="计算城市与订单小计对应的运费。",
            schema={"city": str, "subtotal": float},
            required_scope="shipping:quote",
            handler=data.shipping,
        )
    )
    return registry


def parse_tool_call(payload: str) -> tuple[str, dict[str, Any]]:
    raw = json.loads(payload)
    if not isinstance(raw, dict) or set(raw) != {"name", "arguments"}:
        raise ToolValidationError("tool call must contain only name and arguments")
    if not isinstance(raw["name"], str) or not isinstance(raw["arguments"], dict):
        raise ToolValidationError("invalid tool call types")
    return raw["name"], raw["arguments"]
