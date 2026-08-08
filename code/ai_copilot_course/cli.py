"""Course CLI used in week 1 and retained as a regression surface."""

from __future__ import annotations

import argparse
import json

from .llm import MockLLMClient


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Offline AI Assistant CLI")
    parser.add_argument("prompt", help="问题或指令")
    parser.add_argument("--json", action="store_true", dest="as_json", help="输出结构化 JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    client = MockLLMClient()
    if args.as_json:
        print(client.complete_structured(args.prompt).to_json())
    else:
        print(client.complete(args.prompt))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
