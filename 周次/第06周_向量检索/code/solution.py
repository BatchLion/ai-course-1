"""第 06 周离线参考实现。"""

from ai_copilot_course.documents import ParsedDocument, chunk_document
from ai_copilot_course.retrieval import VectorStore, rerank

def main():
    docs = [ParsedDocument("refund", "refund.md", "退款审核通过后1–3个工作日到账。", {}), ParsedDocument("shipping", "shipping.md", "满99元免基础运费。", {})]
    store = VectorStore(); [store.add(chunk_document(doc, size=40, overlap=5)) for doc in docs]
    for hit in rerank("退款多久到账", store.search("退款多久到账", top_k=2)):
        print(hit.chunk.metadata.get("source"), round(hit.final_score, 4), hit.chunk.text)

if __name__ == "__main__":
    main()
