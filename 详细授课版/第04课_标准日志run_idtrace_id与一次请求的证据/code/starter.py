"""第04课练习起点：构造四 span JSONL 并隔离敏感值与原文。"""


SENSITIVE = {"api_key", "authorization", "phone", "email"}
RAW_TEXT_KEYS = {"message", "prompt", "raw_prompt", "raw_response", "response_text"}


def safe(value):
    # TODO: 递归脱敏；敏感值用***，禁止记录的原文字段用[omitted]。
    raise NotImplementedError


def make_event(
    timestamp: str,
    name: str,
    trace_id: str,
    span_id: str,
    parent_span_id: str | None,
    status: str,
    duration_ms: float,
    attributes: dict,
) -> dict:
    # TODO: 校验时间、ID、状态、耗时并只保存safe(attributes)。
    raise NotImplementedError


def build_request_trace(schema_errors: list[str]) -> list[dict]:
    # TODO: request/llm/parser/response四个span共用trace_id。
    raise NotImplementedError


def jsonl_lines(events: list[dict]) -> list[str]:
    # TODO: 每个元素必须是可独立json.loads的一行。
    raise NotImplementedError
