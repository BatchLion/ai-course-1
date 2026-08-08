"""第 04 周离线参考实现。"""

from pathlib import Path
import tempfile
from ai_copilot_course.documents import dump_documents, load_document

def main():
    with tempfile.TemporaryDirectory() as d:
        source = Path(d) / "policy.md"
        source.write_text("# 退款  \n\n\n审核通过后 1–3 个工作日到账。", encoding="utf-8")
        document = load_document(source)
        target = Path(d) / "parsed_docs.json"
        dump_documents([document], target)
        print(target.read_text(encoding="utf-8"))

if __name__ == "__main__":
    main()
