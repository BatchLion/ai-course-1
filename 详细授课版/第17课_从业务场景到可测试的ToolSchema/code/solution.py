"""第17课：严格参数契约、语义校验和无副作用退款草稿。"""

from __future__ import annotations

import copy
import json
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


@dataclass(frozen=True)
class ToolResult:
    ok: bool
    code: str
    data: dict[str, object]
    message: str
    rule_id: str | None


def refund_schema() -> dict[str, object]:
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["amount", "currency", "reason"],
        "properties": {
            "amount": {"type": "number", "exclusiveMinimum": 0},
            "currency": {"type": "string", "enum": ["CNY"]},
            "reason": {"type": "string", "enum": ["not_needed", "damaged", "late"]},
        },
    }


def validate_args(schema: dict[str, object], args: dict[str, object]) -> None:
    properties = schema["properties"]
    required = schema["required"]
    missing = [name for name in required if name not in args]
    if missing:
        raise ValueError(f"missing required fields: {', '.join(missing)}")
    unknown = sorted(set(args) - set(properties))
    if schema.get("additionalProperties") is False and unknown:
        raise ValueError(f"unknown fields: {', '.join(unknown)}")
    for name, rule in properties.items():
        if name not in args:
            continue
        value = args[name]
        expected = rule["type"]
        valid_type = (
            expected == "number" and isinstance(value, (int, float, Decimal)) and not isinstance(value, bool)
        ) or (expected == "string" and isinstance(value, str))
        if not valid_type:
            raise ValueError(f"{name} must be {expected}")
        if expected == "number":
            try:
                number = Decimal(str(value))
            except (InvalidOperation, ValueError):
                raise ValueError(f"{name} must be a finite number") from None
            if not number.is_finite():
                raise ValueError(f"{name} must be a finite number")
        if "enum" in rule and value not in rule["enum"]:
            raise ValueError(f"{name} must be one of {rule['enum']}")
        if "exclusiveMinimum" in rule and number <= Decimal(str(rule["exclusiveMinimum"])):
            raise ValueError(f"{name} must be greater than {rule['exclusiveMinimum']}")


def money(value: object) -> Decimal:
    if isinstance(value, bool):
        raise ValueError("money must not be boolean")
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("money must be a finite decimal") from None
    if not amount.is_finite():
        raise ValueError("money must be a finite decimal")
    quantized = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if amount != quantized:
        raise ValueError("money supports at most two decimal places")
    return quantized


def draft_refund(order: dict[str, object], args: dict[str, object]) -> ToolResult:
    """只生成草稿；绝不改变 order，也不产生资金副作用。"""
    before = copy.deepcopy(order)
    validate_args(refund_schema(), args)
    if args["currency"] != order["currency"]:
        result = ToolResult(False, "CURRENCY_MISMATCH", {}, "币种与订单不一致", "refund.currency")
    elif order["status"] not in {"paid", "partially_refunded"}:
        result = ToolResult(False, "ORDER_NOT_REFUNDABLE", {}, "订单状态不可退款", "refund.status")
    else:
        amount = money(args["amount"])
        remaining = money(order["paid_amount"]) - money(order["refunded_amount"])
        if amount > remaining:
            result = ToolResult(
                False,
                "AMOUNT_EXCEEDS_REMAINING",
                {"max_refundable": f"{remaining:.2f}", "suggested_amount": f"{remaining:.2f}"},
                "申请金额超过剩余实付",
                "refund.remaining_balance",
            )
        else:
            result = ToolResult(
                True,
                "DRAFT_CREATED",
                {
                    "action_level": "draft",
                    "amount": f"{amount:.2f}",
                    "currency": args["currency"],
                    "order_id": order["order_id"],
                    "reason": args["reason"],
                },
                "退款草稿已生成，尚未执行",
                "refund.remaining_balance",
            )
    if order != before:
        raise AssertionError("draft_refund must not mutate the trusted order")
    return result


def main() -> None:
    order = {
        "currency": "CNY",
        "order_id": "A12",
        "paid_amount": 399.0,
        "refunded_amount": 100.0,
        "status": "partially_refunded",
    }
    result = draft_refund(order, {"amount": 399, "currency": "CNY", "reason": "not_needed"})
    print(json.dumps(asdict(result), ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
