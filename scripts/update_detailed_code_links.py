#!/usr/bin/env python3
"""Attach per-lesson runnable code to manifests, handbooks, and indexes."""

from __future__ import annotations

import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DETAIL_ROOT = ROOT / "详细授课版"
MANIFEST_PATH = DETAIL_ROOT / "manifest.json"
START = "<!-- lesson-code:start -->"
END = "<!-- lesson-code:end -->"


def pad(value: int) -> str:
    return f"{value:02d}"


def code_section(item: dict[str, object]) -> str:
    lesson = int(item["lesson"])
    return f"""{START}
## 可验证配套代码

本课不是只阅读代码片段。请进入 [配套代码目录](code/README.md)，完成可重复的运行与测试：

```bash
cd code
python3 solution.py
python3 -m unittest -q test_solution.py
```

- [学员起始代码](code/starter.py)：保留接口、示例输入和待完成任务。
- [参考实现](code/solution.py)：本课核心实现，可离线运行。
- [可执行验收](code/test_solution.py)：覆盖成功路径、失败路径和工程不变量。
- [黄金输出](code/expected_output.json)：`solution.py` 的标准 JSON 输出。
- 单课总合同验证：`python3 ../../../scripts/verify_detailed_lessons.py --lesson {lesson}`。

判断“完成”的标准是输出与黄金文件一致且测试通过，而不是脚本仅仅没有报错。
{END}

"""


def update_handbook(path: Path, item: dict[str, object]) -> None:
    text = path.read_text("utf-8")
    if START in text and END in text:
        before, rest = text.split(START, 1)
        _, after = rest.split(END, 1)
        text = before.rstrip() + "\n\n" + after.lstrip()
    marker = "## 代码精讲"
    if marker not in text:
        raise ValueError(f"missing handbook marker: {path}")
    text = text.replace(marker, code_section(item) + marker, 1)
    path.write_text(text, "utf-8")


def build_index(manifest: list[dict[str, object]]) -> str:
    cards = []
    for item in manifest:
        folder = str(item["folder"])
        title = html.escape(str(item["title"]))
        stage = html.escape(str(item["stage"]))
        question = html.escape(str(item["essential_question"]))
        cards.append(
            f'<article data-text="{title} 第{item["week"]}周 {stage}">'
            f'<p>LESSON {pad(int(item["lesson"]))} · WEEK {pad(int(item["week"]))}{item["session"]}</p>'
            f'<h2>{title}</h2><p>{question}</p><nav>'
            f'<a href="{folder}/{item["deck"]}">详细课件</a>'
            f'<a href="{folder}/{item["handbook"]}">配套讲义</a>'
            f'<a href="{folder}/code/README.md">配套代码</a>'
            "</nav></article>"
        )
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>40节详细授课版</title><style>body{{margin:0;background:#f4f4f2;color:#111;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}}header,main,footer{{max-width:1180px;margin:auto;padding:32px}}header{{padding-top:64px}}h1{{font-size:clamp(2.8rem,7vw,6rem);line-height:.95;margin:.2em 0}}input{{width:min(560px,90%);padding:14px;border:1px solid #888;font-size:16px}}main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:16px}}article{{background:white;padding:24px;border-top:5px solid #3d8dff}}article p:first-child{{color:#2874df;font-weight:700;letter-spacing:.06em}}h2{{font-size:1.22rem}}nav{{display:flex;flex-wrap:wrap;gap:14px}}a{{color:#174f9e;text-decoration:none;border-bottom:1px solid currentColor}}footer{{border-top:1px solid #bbb}}</style></head><body><header><p>20 周 · 40 节 · 每节 150 分钟</p><h1>详细授课版<br>课件、讲义与代码</h1><p>每节固定 28 页可编辑课件、逐知识点讲义，以及可运行、可测试、可比对黄金输出的配套代码。</p><label>筛选：<input id="q" placeholder="例如 RAG、SQL、LoRA、安全"></label></header><main>{''.join(cards)}</main><footer><a href="README.md">使用说明</a> · <a href="配套代码索引.md">代码索引</a> · <a href="质量验收报告.md">质量报告</a> · <a href="../课程包索引.html">返回周级索引</a></footer><script>const q=document.querySelector('#q');q.addEventListener('input',()=>{{const v=q.value.toLowerCase();document.querySelectorAll('article').forEach(x=>x.hidden=!x.dataset.text.toLowerCase().includes(v))}})</script></body></html>'''


def build_code_index(manifest: list[dict[str, object]]) -> str:
    lines = [
        "# 40 节可验证配套代码索引",
        "",
        "每课均可在对应 `code/` 目录运行 `python3 solution.py`，并用 `python3 -m unittest -q test_solution.py` 验收。仓库级总验证命令：",
        "",
        "```bash",
        "python3 scripts/verify_detailed_lessons.py",
        "```",
        "",
        "| 课次 | 主题 | 代码与验证 |",
        "|---:|---|---|",
    ]
    for item in manifest:
        folder = str(item["folder"])
        lines.append(
            f'| {pad(int(item["lesson"]))} | {item["title"]} | '
            f'[README]({folder}/code/README.md) · '
            f'[solution]({folder}/code/solution.py) · '
            f'[tests]({folder}/code/test_solution.py) · '
            f'[expected]({folder}/code/expected_output.json) |'
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text("utf-8"))
    for item in manifest:
        folder = DETAIL_ROOT / str(item["folder"])
        code_readme = folder / "code" / "README.md"
        if not code_readme.is_file():
            raise FileNotFoundError(code_readme)
        item["code"] = "code/README.md"
        item["run"] = "python3 solution.py"
        item["test"] = "python3 -m unittest -q test_solution.py"
        update_handbook(folder / str(item["handbook"]), item)

    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", "utf-8")
    (DETAIL_ROOT / "详细授课版索引.html").write_text(build_index(manifest), "utf-8")
    (DETAIL_ROOT / "配套代码索引.md").write_text(build_code_index(manifest), "utf-8")
    print(json.dumps({"lessons": len(manifest), "handbooks": len(manifest)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
