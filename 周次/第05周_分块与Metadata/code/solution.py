"""第 05 周离线参考实现。"""

from ai_copilot_course.documents import ParsedDocument, asset_report, chunk_document

def main():
    doc = ParsedDocument("faq", "faq.md", "退款审核规则。运费计算规则。库存查询规则。" * 8, {"type": "faq"})
    chunks = chunk_document(doc, size=40, overlap=8)
    print(asset_report([doc], chunks))
    print(chunks[0])

if __name__ == "__main__":
    main()
