"""第30课起步代码：严格公开配置、Episode v2 与真实 Mock Replay。"""

from typing import Any, Callable


def validate_public_config(config: dict[str, Any]) -> None:
    """TODO：按固定 Schema 校验键、类型、范围，并拒绝任何秘密标记。"""
    raise NotImplementedError


def build_episode(**fields: Any) -> dict[str, Any]:
    """TODO：保存 expected、result、公开配置指纹、versions、artifact_refs 与关联键。"""
    raise NotImplementedError


def replay_episode(
    episode: dict[str, Any],
    *,
    runner: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]],
) -> dict[str, Any]:
    """TODO：真实调用 runner，区分 recorded_match 与 expected_match，禁止常量 True。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成三个 TODO 后运行 test_solution.py。")
