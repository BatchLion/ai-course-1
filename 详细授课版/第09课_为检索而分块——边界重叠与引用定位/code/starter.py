"""第09课练习起点：实现原文可逆、同heading合并的稳定Chunk。"""


def paragraph_chunks(doc: dict, min_size: int = 12, version: str = "paragraph-v2") -> list[dict]:
    # TODO: 解析Markdown heading_path，短块仅在相同非空路径内合并。
    # TODO: chunk text必须始终等于原文的position半开切片。
    raise NotImplementedError


def chunk_documents(documents: list[dict], min_size: int = 12) -> list[dict]:
    # TODO: 逐文档调用，绝不先拼接多份原文。
    raise NotImplementedError


def validate_positions(doc: dict, chunks: list[dict]) -> bool:
    # TODO: 对每个块断言doc[text][start:end]与chunk text字节一致。
    raise NotImplementedError
