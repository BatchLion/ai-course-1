"""第30课起步代码：完成稳定指纹、Episode 合同和 Mock 重放。"""

from typing import Any


def canonical_json(public_config: dict[str, Any]) -> str:
    """TODO：拒绝秘密字段、NaN 和非 JSON 类型，再按键排序序列化。"""
    raise NotImplementedError


def config_fingerprint(public_config: dict[str, Any]) -> str:
    """TODO：对 canonical_json 计算稳定 SHA-256 指纹。"""
    raise NotImplementedError


def build_episode(**fields: Any) -> dict[str, Any]:
    """TODO：构造 episode.v1，并保留 schema_error/tool_error 样本。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("请完成三个 TODO，再运行 test_solution.py。")
