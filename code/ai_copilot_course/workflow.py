"""Explicit state workflow for a tool-using quotation Agent."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .tools import PermissionContext, ToolRegistry


class QuoteState(str, Enum):
    COLLECT = "collect"
    LOOKUP = "lookup"
    CALCULATE = "calculate"
    REVIEW = "review"
    DONE = "done"
    FAILED = "failed"


@dataclass
class QuoteContext:
    sku: str | None = None
    quantity: int | None = None
    city: str | None = None
    state: QuoteState = QuoteState.COLLECT
    product: dict[str, Any] | None = None
    quote: dict[str, Any] | None = None
    history: list[dict[str, str]] = field(default_factory=list)
    error: str | None = None

    def transition(self, target: QuoteState, reason: str) -> None:
        self.history.append({"from": self.state.value, "to": target.value, "reason": reason})
        self.state = target


class QuoteAgent:
    def __init__(self, registry: ToolRegistry, permission: PermissionContext) -> None:
        self.registry = registry
        self.permission = permission

    def run(self, context: QuoteContext) -> QuoteContext:
        try:
            if context.state in {QuoteState.DONE, QuoteState.FAILED}:
                return context
            if not context.sku or not context.city or context.quantity is None:
                context.transition(QuoteState.COLLECT, "缺少 SKU、数量或城市")
                return context
            if context.quantity <= 0:
                raise ValueError("quantity must be positive")
            context.transition(QuoteState.LOOKUP, "参数齐全，查询商品")
            context.product = self.registry.call(
                "get_product", {"sku": context.sku}, permission=self.permission
            )
            if "error" in context.product:
                raise LookupError("product not found")
            if int(context.product["stock"]) < context.quantity:
                raise ValueError("insufficient stock")
            context.transition(QuoteState.CALCULATE, "库存满足，计算运费")
            subtotal = float(context.product["price"]) * context.quantity
            shipping = self.registry.call(
                "quote_shipping",
                {"city": context.city, "subtotal": float(subtotal)},
                permission=self.permission,
            )
            context.quote = {
                "subtotal": subtotal,
                "shipping_fee": shipping["shipping_fee"],
                "total": subtotal + float(shipping["shipping_fee"]),
            }
            context.transition(QuoteState.REVIEW, "报价已生成，等待校验")
            context.transition(QuoteState.DONE, "字段与金额校验通过")
        except Exception as exc:
            context.error = str(exc)
            context.transition(QuoteState.FAILED, type(exc).__name__)
        return context
