"""第02课：结构化校验、真实 CLI 参数和原子输出。"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path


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


def run_once(model: MockModel, output_format: str) -> dict:
    reply = parse_reply(model.generate())
    return {
        "format": output_format,
        "model_calls": model.call_count,
        "payload": render_reply(reply, output_format),
    }


def write_atomic(path: Path, content: str) -> None:
    path = Path(path)
    descriptor, temporary_name = tempfile.mkstemp(
        dir=path.parent,
        prefix=f".{path.name}.",
        suffix=".tmp",
        text=True,
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(content)
            stream.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="lesson02")
    parser.add_argument("--format", choices=("json", "text"), default="json")
    parser.add_argument("--output", type=Path)
    return parser


def default_model() -> MockModel:
    raw = json.dumps(
        {"answer": "需要订单号", "evidence": ["退款规则第2条"], "confidence_flag": "high"},
        ensure_ascii=False,
    )
    return MockModel(raw)


def main(argv: list[str] | None = None, model: MockModel | None = None) -> int:
    args = build_parser().parse_args(argv)
    active_model = model or default_model()
    try:
        envelope = run_once(active_model, args.format)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    serialized = json.dumps(envelope, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if args.output is not None:
        write_atomic(args.output, serialized)
    print(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
