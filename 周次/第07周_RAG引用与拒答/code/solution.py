"""第 07 周离线参考实现。"""

from ai_copilot_course.documents import ParsedDocument, chunk_document
from ai_copilot_course.llm import MockLLMClient
from ai_copilot_course.rag import RAGService
from ai_copilot_course.retrieval import VectorStore

def main():
    doc = ParsedDocument("policy", "policy.md", "退款通常在审核通过后1–3个工作日原路返回。", {})
    store = VectorStore(); store.add(chunk_document(doc, size=50, overlap=5))
    result = RAGService(store, MockLLMClient(), threshold=-1).answer("退款多久？")
    print(result)

if __name__ == "__main__":
    main()
