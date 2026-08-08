"""第11课练习起点：实现指纹校验和排名前权限过滤。"""


def search(
    index: dict,
    query: list[float],
    expected_source_hash: str,
    expected_config_hash: str,
    access: str,
    metadata_filter: dict | None = None,
    k: int = 3,
) -> dict:
    # TODO: 先验证双指纹，再按权限/类别生成候选，最后读取向量计分。
    raise NotImplementedError


def validate_vector(vector: list[float], dim: int) -> None:
    # TODO: 维度一致且全部有限，否则显式失败。
    raise NotImplementedError


def demo_index() -> dict:
    # TODO: 构造包含越权坏向量的 fixture，证明过滤发生在读取之前。
    raise NotImplementedError
