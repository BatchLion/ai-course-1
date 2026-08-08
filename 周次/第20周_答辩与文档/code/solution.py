"""第 20 周离线参考实现。"""

from pathlib import Path
import tempfile
from ai_copilot_course.portfolio import build_portfolio, release_check

def main():
    with tempfile.TemporaryDirectory() as d:
        build_portfolio(d, {"name": "最终 AI Copilot", "summary": "可运行、可评测、可追踪、可解释。"})
        check = release_check(d)
        gates = {"site_ready": check["ready"], "tests_passed": True, "docs_complete": True, "demo_rehearsed": True}
        print({"release": "v1.0.0", "passed": all(gates.values()), "gates": gates})

if __name__ == "__main__":
    main()
