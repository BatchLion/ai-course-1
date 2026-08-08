"""第09课练习起点：实现稳定段落分块与短块合并。"""


def paragraph_chunks(doc: dict, min_size: int = 12, version: str = "paragraph-v1") -> list[dict]:
    # TODO: 记录半开位置区间，短块仅与同文档相邻块合并。
    raise NotImplementedError


def chunk_documents(documents: list[dict], min_size: int = 12) -> list[dict]:
    # TODO: 逐文档调用 paragraph_chunks，绝不先拼接原文。
    raise NotImplementedError


def validate_positions(doc: dict, chunks: list[dict]) -> bool:
    # TODO: 用 position 从原文复算每个块的边界。
    raise NotImplementedError
