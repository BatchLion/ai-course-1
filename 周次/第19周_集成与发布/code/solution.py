"""第 19 周离线参考实现。"""

from pathlib import Path
import tempfile
from ai_copilot_course.portfolio import build_portfolio, release_check, write_release_manifest

def main():
    with tempfile.TemporaryDirectory() as d:
        build_portfolio(d, {"name": "AI Copilot RC1", "modules": ["RAG", "Agent", "ChatBI"]})
        manifest = Path(d) / "release.json"; write_release_manifest(d, manifest)
        print(release_check(d)); print(manifest.read_text(encoding="utf-8"))

if __name__ == "__main__":
    main()
