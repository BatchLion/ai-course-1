"""Retrieval-augmented answering with citations and explicit refusal."""

from __future__ import annotations

from dataclasses import dataclass

from .llm import LLMClient
from .retrieval import SearchResult, VectorStore, rerank, tokens


@dataclass(frozen=True)
class Citation:
    source: str
    chunk_id: str
    quote: str
    score: float


@dataclass(frozen=True)
class RAGAnswer:
    answer: str
    citations: list[Citation]
    refused: bool


class RAGService:
    def __init__(
        self,
        store: VectorStore,
        llm: LLMClient,
        *,
        threshold: float = 0.18,
        use_reranker: bool = True,
    ) -> None:
        self.store = store
        self.llm = llm
        self.threshold = threshold
        self.use_reranker = use_reranker

    def retrieve(self, question: str, top_k: int = 3) -> list[SearchResult]:
        candidates = self.store.search(question, top_k=max(top_k * 2, top_k))
        ranked = rerank(question, candidates) if self.use_reranker else candidates
        return ranked[:top_k]

    def answer(self, question: str, top_k: int = 3) -> RAGAnswer:
        results = self.retrieve(question, top_k)
        if not results:
            return RAGAnswer("知识库中没有可用资料，暂不作答。", [], True)
        best_score = results[0].final_score if self.use_reranker else results[0].vector_score
        if best_score < self.threshold:
            return RAGAnswer("现有资料不足以支持可靠回答，请补充信息。", [], True)
        context = "\n".join(
            f"[{index}] {result.chunk.text}" for index, result in enumerate(results, 1)
        )
        prompt = (
            "请只依据给定资料回答；若资料不足就明确拒答。"
            f"\n问题：{question}\n资料：\n{context}"
        )
        reply = self.llm.complete_structured(prompt)
        answer = reply.answer
        refused = reply.confidence < 0.3 or any(
            phrase in answer for phrase in ["没有足够依据", "资料不足", "暂不作答"]
        )
        if refused:
            return RAGAnswer(answer=answer, citations=[], refused=True)
        answer_tokens = set(tokens(answer))
        supported: list[SearchResult] = []
        for result in results:
            chunk_tokens = set(tokens(result.chunk.text))
            overlap = len(answer_tokens & chunk_tokens) / max(len(answer_tokens), 1)
            if overlap >= 0.15:
                supported.append(result)
        citations = [
            Citation(
                source=result.chunk.metadata.get("source", "unknown"),
                chunk_id=result.chunk.chunk_id,
                quote=result.chunk.text[:80],
                score=round(
                    result.final_score if self.use_reranker else result.vector_score,
                    4,
                ),
            )
            for result in supported
        ]
        if not citations:
            return RAGAnswer("检索到了候选资料，但答案未通过证据支持检查。", [], True)
        return RAGAnswer(answer=answer, citations=citations, refused=False)
