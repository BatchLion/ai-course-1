"""第06课练习起点：实现可复现的 Hash 向量与困难样例报告。"""


def embed(text: str, dim: int = 32) -> list[float]:
    # TODO: 使用 sha256 分桶并进行 L2 归一化；拒绝空向量。
    raise NotImplementedError


def cosine(left: list[float], right: list[float]) -> float:
    # TODO: 先验证维度，再计算点积。
    raise NotImplementedError


def rank(query: str, documents: list[dict], dim: int = 32) -> list[dict]:
    # TODO: 分数降序、doc_id升序，输出稳定排名。
    raise NotImplementedError


def build_report() -> dict:
    # TODO: 保留包含否定词的 hard negative，而不是删除预期失败。
    raise NotImplementedError
