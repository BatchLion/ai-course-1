"""第04课练习起点：补齐递归脱敏和 parser.validate 子 span。"""


SENSITIVE = {"api_key", "authorization", "phone", "email"}


def safe(value):
    # TODO: 递归处理字典与列表；敏感键大小写不敏感。
    raise NotImplementedError


def make_event(
    name: str,
    trace_id: str,
    span_id: str,
    parent_span_id: str | None,
    status: str,
    duration_ms: float,
    attributes: dict,
) -> dict:
    # TODO: 校验 ID、状态和耗时，且只记录 safe(attributes)。
    raise NotImplementedError


def build_validation_trace(schema_errors: list[str]) -> list[dict]:
    # TODO: root 与 parser span 共用 trace_id，错误只记录计数。
    raise NotImplementedError
