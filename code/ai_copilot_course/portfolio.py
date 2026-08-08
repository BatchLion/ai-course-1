"""Generate a dependency-free portfolio shell and verify release readiness."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any


def build_portfolio(output_dir: str | Path, profile: dict[str, Any]) -> list[Path]:
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    name = html.escape(str(profile.get("name", "AI Copilot 学员")))
    summary = html.escape(str(profile.get("summary", "一个可验证、可追踪的 AI 应用工程作品集。")))
    modules = profile.get("modules", ["RAG", "Agent", "ChatBI"])
    cards = "".join(f"<article><h2>{html.escape(str(module))}</h2><p>查看演示与评测证据</p></article>" for module in modules)
    index = target / "index.html"
    index.write_text(
        f"""<!doctype html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">
<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">
<title>{name} · AI Copilot</title><link rel=\"stylesheet\" href=\"style.css\"></head>
<body><nav><a href=\"index.html\">首页</a><a href=\"evidence.html\">评测证据</a></nav>
<main><p class=\"eyebrow\">AI APPLICATION ENGINEERING</p><h1>{name}</h1><p>{summary}</p>
<section>{cards}</section></main></body></html>""",
        encoding="utf-8",
    )
    evidence = target / "evidence.html"
    evidence.write_text(
        "<!doctype html><html lang='zh-CN'><meta charset='utf-8'><title>评测证据</title>"
        "<link rel='stylesheet' href='style.css'><main><h1>评测证据</h1>"
        "<p>在此连接 RAG、模型选型与 Agent 安全报告。</p></main></html>",
        encoding="utf-8",
    )
    style = target / "style.css"
    style.write_text(
        "body{font-family:system-ui,sans-serif;margin:0;background:#f5f3ee;color:#171717}"
        "nav,main{max-width:1080px;margin:auto;padding:24px}nav{display:flex;gap:20px}"
        "h1{font-size:clamp(2.5rem,8vw,6rem);line-height:.95}section{display:grid;"
        "grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}article{background:white;"
        "padding:24px;border-top:4px solid #17766f}.eyebrow{color:#a43b2a;letter-spacing:.12em}",
        encoding="utf-8",
    )
    return [index, evidence, style]


def release_check(root: str | Path) -> dict[str, object]:
    base = Path(root)
    expected = ["index.html", "evidence.html", "style.css"]
    missing = [
        name
        for name in expected
        if not (base / name).exists() or (base / name).stat().st_size == 0
    ]
    files = [path.name for path in base.iterdir()] if base.exists() else []
    return {"ready": not missing, "missing": missing, "files": sorted(files)}


def write_release_manifest(root: str | Path, path: str | Path) -> None:
    Path(path).write_text(json.dumps(release_check(root), ensure_ascii=False, indent=2), encoding="utf-8")
