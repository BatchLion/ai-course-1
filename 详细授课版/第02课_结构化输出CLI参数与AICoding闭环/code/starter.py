"""第02课练习起点：实现结构化校验、CLI choices 与原子输出。"""

import argparse
from pathlib import Path


def parse_reply(raw: str) -> dict:
    # TODO: 区分 JSON 语法、顶层类型、字段、列表项与枚举错误。
    raise NotImplementedError


def render_reply(reply: dict, output_format: str) -> object:
    # TODO: json/text 都读取同一个已验证对象。
    raise NotImplementedError


def run_once(model, output_format: str) -> dict:
    # TODO: 保证每次 CLI 执行只调用模型一次。
    raise NotImplementedError


def write_atomic(path: Path, content: str) -> None:
    # TODO: 先写同目录临时文件，成功后原子替换。
    raise NotImplementedError


def build_parser() -> argparse.ArgumentParser:
    # TODO: --format 只能是 json 或 text；可选 --output。
    raise NotImplementedError


def main(argv: list[str] | None = None, model=None) -> int:
    # TODO: 解析/验证失败写 stderr 并返回非零，不能破坏旧输出文件。
    raise NotImplementedError
