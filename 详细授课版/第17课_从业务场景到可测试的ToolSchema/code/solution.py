"""第17课：严格参数契约、语义校验和无副作用退款草稿。"""

from __future__ import annotations

import copy
import json
from dataclasses import asdict, dataclass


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
            expected == "number" and isinstance(value, (int, float)) and not isinstance(value, bool)
        ) or (expected == "string" and isinstance(value, str))
        if not valid_type:
            raise ValueError(f"{name} must be {expected}")
        if "enum" in rule and value not in rule["enum"]:
            raise ValueError(f"{name} must be one of {rule['enum']}")
        if "exclusiveMinimum" in rule and value <= rule["exclusiveMinimum"]:
            raise ValueError(f"{name} must be greater than {rule['exclusiveMinimum']}")


def draft_refund(order: dict[str, object], args: dict[str, object]) -> ToolResult:
    """只生成草稿；绝不改变 order，也不产生资金副作用。"""
    before = copy.deepcopy(order)
    validate_args(refund_schema(), args)
    if args["currency"] != order["currency"]:
        result = ToolResult(False, "CURRENCY_MISMATCH", {}, "币种与订单不一致", "refund.currency")
    elif order["status"] not in {"paid", "partially_refunded"}:
        result = ToolResult(False, "ORDER_NOT_REFUNDABLE", {}, "订单状态不可退款", "refund.status")
    else:
        remaining = round(float(order["paid_amount"]) - float(order["refunded_amount"]), 2)
        if float(args["amount"]) > remaining:
            result = ToolResult(
                False,
                "AMOUNT_EXCEEDS_REMAINING",
                {"max_refundable": remaining, "suggested_amount": remaining},
                "申请金额超过剩余实付",
                "refund.remaining_balance",
            )
        else:
            result = ToolResult(
                True,
                "DRAFT_CREATED",
                {
                    "action_level": "draft",
                    "amount": float(args["amount"]),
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
