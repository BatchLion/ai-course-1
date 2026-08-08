"""第17课练习起点：实现严格 Schema 校验与无副作用草稿。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ToolResult:
    ok: bool
    code: str
    data: dict[str, object]
    message: str
    rule_id: str | None


def validate_args(schema: dict[str, object], args: dict[str, object]) -> None:
    # TODO: required、type、enum、exclusiveMinimum、additionalProperties=false，并拒绝 NaN/Infinity/bool。
    raise NotImplementedError


def draft_refund(order: dict[str, object], args: dict[str, object]) -> ToolResult:
    # TODO: 用 Decimal 做金额校验，再读取可信订单做语义校验；不得修改 order。
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成 TODO 后验证成功草稿与超额拒绝两条路径")
