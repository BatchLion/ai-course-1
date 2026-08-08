"""第 02 周离线参考实现。"""

from pathlib import Path
import tempfile
from ai_copilot_course.observability import JsonlLogger, TraceContext, read_jsonl

def main():
    with tempfile.TemporaryDirectory() as d:
        logger = JsonlLogger(Path(d) / "app.jsonl")
        trace = TraceContext()
        logger.emit("request.received", trace=trace, payload={"path": "/chat"})
        with logger.span("mock_llm", trace=trace):
            answer = "ok"
        logger.emit("response.sent", trace=trace, payload={"answer": answer})
        print(read_jsonl(Path(d) / "app.jsonl"))

if __name__ == "__main__":
    main()
