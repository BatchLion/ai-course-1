"""第36课起步代码：把项目数据安全地渲染为语义 HTML。"""

from typing import Any


def safe_local_url(value: Any) -> bool:
    """TODO：拒绝 scheme、站外域名、绝对路径、反斜杠和路径穿越。"""
    raise NotImplementedError


def render_card(project: dict[str, Any]) -> str:
    """TODO：转义内容并使用 article、heading、普通链接和状态文本。"""
    raise NotImplementedError


def build_portfolio(projects: list[dict[str, Any]], link_targets: set[str]) -> str:
    """TODO：先校验数据与断链，再生成离线、响应式、无JS也完整的页面。"""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("完成静态构建器后运行 test_solution.py。")
