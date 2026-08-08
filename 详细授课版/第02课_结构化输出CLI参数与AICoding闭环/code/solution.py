"""第02课：模型 JSON 先验证，再由同一业务对象渲染两种 CLI 格式。"""

from __future__ import annotations

import json


REQUIRED = {"answer": str, "evidence": list, "confidence_flag": str}
ALLOWED_CONFIDENCE = {"high", "low", "unknown"}


def parse_reply(raw: str) -> dict:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("model output is not JSON") from exc
    if not isinstance(value, dict):
        raise ValueError("reply must be an object")
    for field, expected_type in REQUIRED.items():
        if field not in value or not isinstance(value[field], expected_type):
            raise ValueError(f"invalid field: {field}")
    if not all(isinstance(item, str) for item in value["evidence"]):
        raise ValueError("evidence items must be strings")
    if value["confidence_flag"] not in ALLOWED_CONFIDENCE:
        raise ValueError("invalid confidence_flag")
    return {
        "answer": value["answer"],
        "confidence_flag": value["confidence_flag"],
        "evidence": list(value["evidence"]),
    }


def render_reply(reply: dict, output_format: str) -> object:
    if output_format == "json":
        return dict(reply)
    if output_format == "text":
        evidence = "；".join(reply["evidence"]) or "无"
        return f"答案：{reply['answer']}｜证据：{evidence}｜置信标记：{reply['confidence_flag']}"
    raise ValueError("format must be json or text")


class MockModel:
    def __init__(self, raw: str) -> None:
        self.raw = raw
        self.call_count = 0

    def generate(self) -> str:
        self.call_count += 1
        return self.raw


def run_once(model: MockModel) -> dict:
    reply = parse_reply(model.generate())
    return {
        "json": render_reply(reply, "json"),
        "model_calls": model.call_count,
        "text": render_reply(reply, "text"),
    }


def main() -> None:
    raw = json.dumps(
        {"answer": "需要订单号", "evidence": ["退款规则第2条"], "confidence_flag": "high"},
        ensure_ascii=False,
    )
    print(json.dumps(run_once(MockModel(raw)), ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
