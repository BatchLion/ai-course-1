"""第 18 周离线参考实现。"""

from pathlib import Path
import tempfile
from ai_copilot_course.portfolio import build_portfolio, release_check

def main():
    with tempfile.TemporaryDirectory() as d:
        files = build_portfolio(d, {"name": "学员作品集", "modules": ["RAG", "Agent", "ChatBI"]})
        print([Path(file).name for file in files]); print(release_check(d))

if __name__ == "__main__":
    main()
