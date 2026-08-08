"""第36课：从结构化数据构建无 JavaScript 也可用的静态作品集。"""

from __future__ import annotations

import html
import json
from pathlib import PurePosixPath
from typing import Any
from urllib.parse import urlsplit


REQUIRED_FIELDS = {"slug", "title", "summary", "status", "case_url", "evidence"}


def safe_local_url(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or value.startswith(("/", "//")):
        return False
    path = PurePosixPath(parsed.path)
    return bool(path.parts) and ".." not in path.parts and path.parts[0] not in {"", "."}


def validate_project(project: dict[str, Any], link_targets: set[str]) -> None:
    missing = sorted(REQUIRED_FIELDS - project.keys())
    if missing:
        raise ValueError(f"project_missing:{','.join(missing)}")
    if not isinstance(project["title"], str) or not 1 <= len(project["title"]) <= 80:
        raise ValueError(f"invalid_title:{project.get('slug', '<unknown>')}")
    if not isinstance(project["summary"], str) or not 1 <= len(project["summary"]) <= 240:
        raise ValueError(f"invalid_summary:{project['slug']}")
    urls = [project["case_url"], *project["evidence"]]
    for url in urls:
        if not safe_local_url(url):
            raise ValueError(f"unsafe_url:{project['slug']}:{url}")
        if urlsplit(url).path not in link_targets:
            raise ValueError(f"broken_url:{project['slug']}:{url}")


def render_card(project: dict[str, Any]) -> str:
    title = html.escape(project["title"])
    summary = html.escape(project["summary"])
    status = html.escape(project["status"])
    case_url = html.escape(project["case_url"], quote=True)
    evidence_links = "".join(
        f'<li><a href="{html.escape(url, quote=True)}">查看证据 {index}</a></li>'
        for index, url in enumerate(project["evidence"], start=1)
    )
    return (
        f'<article aria-labelledby="project-{html.escape(project["slug"], quote=True)}">'
        f'<p class="status">状态：{status}</p>'
        f'<h2 id="project-{html.escape(project["slug"], quote=True)}">{title}</h2>'
        f'<p>{summary}</p><p><a href="{case_url}">阅读完整案例</a></p>'
        f'<ul aria-label="{title}的证据">{evidence_links}</ul></article>'
    )


def build_portfolio(projects: list[dict[str, Any]], link_targets: set[str]) -> str:
    for project in projects:
        validate_project(project, link_targets)
    cards = "".join(render_card(project) for project in projects)
    return (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>AI应用工程作品集</title><style>'
        'body{font-family:system-ui,sans-serif;margin:auto;max-width:72rem;padding:1rem;line-height:1.6}'
        'a:focus-visible{outline:3px solid #065fd4;outline-offset:3px}'
        '.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,20rem),1fr));gap:1rem}'
        'article{border:1px solid #bbb;border-radius:.5rem;padding:1rem;overflow-wrap:anywhere}'
        '.skip{position:absolute;left:-9999px}.skip:focus{position:static}'
        '</style></head><body><a class="skip" href="#content">跳到主要内容</a>'
        '<header><h1>AI应用工程作品集</h1><nav aria-label="主导航"><a href="index.html">首页</a></nav></header>'
        f'<main id="content"><p>所有核心内容均可离线、无JavaScript阅读。</p><div class="grid">{cards}</div></main>'
        '<footer><p>构建模式：offline-static</p></footer></body></html>'
    )


def demo_projects() -> tuple[list[dict[str, Any]], set[str]]:
    projects = [
        {"slug": "rag", "title": "RAG问答", "summary": "带引用与拒答证据的知识问答。", "status": "已验证", "case_url": "cases/rag.html", "evidence": ["evidence/rag.json"]},
        {"slug": "agent", "title": "安全Agent", "summary": "包含轨迹评测与工具策略门。", "status": "已验证", "case_url": "cases/agent.html", "evidence": ["evidence/agent.json"]},
        {"slug": "chatbi", "title": "ChatBI", "summary": "只读SQL与结果可视化合同。", "status": "演示版", "case_url": "cases/chatbi.html", "evidence": ["evidence/chatbi.json"]},
    ]
    targets = {"index.html", "cases/rag.html", "cases/agent.html", "cases/chatbi.html", "evidence/rag.json", "evidence/agent.json", "evidence/chatbi.json"}
    return projects, targets


def main() -> None:
    projects, targets = demo_projects()
    document = build_portfolio(projects, targets)
    unsafe_error = None
    bad = [dict(projects[0], case_url="javascript:alert(1)")]
    try:
        build_portfolio(bad, targets)
    except ValueError as exc:
        unsafe_error = str(exc)
    output = {
        "article_count": document.count("<article "),
        "core_content_without_javascript": "<script" not in document.casefold(),
        "dangerous_url_rejected": unsafe_error,
        "lesson": 36,
        "offline_assets_only": "http://" not in document and "https://" not in document,
        "semantic_landmarks": {tag: document.count(f"<{tag}") for tag in ("header", "nav", "main", "footer")},
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
