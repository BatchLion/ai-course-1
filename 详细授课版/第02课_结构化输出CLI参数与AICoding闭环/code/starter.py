"""第02课练习起点：补齐结构化校验和共享对象渲染。"""

import json


REQUIRED = {"answer": str, "evidence": list, "confidence_flag": str}


def parse_reply(raw: str) -> dict:
    # TODO: 区分 JSON 语法、顶层类型、缺字段、字段类型与枚举错误。
    raise NotImplementedError


def render_reply(reply: dict, output_format: str) -> object:
    # TODO: json/text 都必须读取同一个已验证 reply。
    raise NotImplementedError


def run_once(model) -> dict:
    # TODO: 保证每次执行只调用模型一次。
    raise NotImplementedError
