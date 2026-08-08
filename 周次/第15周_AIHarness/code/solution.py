"""第 15 周离线参考实现。"""

from pathlib import Path
import tempfile
from ai_copilot_course.harness import Harness

def main():
    with tempfile.TemporaryDirectory() as d:
        harness = Harness(Path(d) / "runs.jsonl")
        print(harness.serialize_result(harness.run("normalize", str.upper, "trace me", metadata={"week": 15})))
        print(harness.export_episodes(Path(d) / "episodes.jsonl"))

if __name__ == "__main__":
    main()
