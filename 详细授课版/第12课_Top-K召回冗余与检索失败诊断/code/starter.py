"""第12课练习起点：计算检索指标并限制每文档块数。"""


def hit_at_k(ranked_doc_ids: list[str], expected: set[str], k: int) -> int:
    # TODO: 前K中至少一个期望文档即命中。
    raise NotImplementedError


def reciprocal_rank(ranked_doc_ids: list[str], expected: set[str]) -> float:
    # TODO: 排名从1开始；未命中为0。
    raise NotImplementedError


def limit_per_document(ranking: list[dict], limit: int) -> list[dict]:
    # TODO: 保留原顺序，每个 doc_id 最多 limit 个块。
    raise NotImplementedError


def evaluate(cases: list[dict], k: int, per_document_limit: int | None = None) -> dict:
    # TODO: 同时输出逐题结果和汇总 Hit@K/MRR/重复率。
    raise NotImplementedError
