"""第10课练习起点：完成资产画像和 access_level 准入门。"""


ALLOWED_ACCESS = {"public", "internal", "restricted"}


def profile(chunks: list[dict], expected_docs: set[str]) -> dict:
    # TODO: 计算长度分位数、文档覆盖、权限计数和异常 chunk_id。
    raise NotImplementedError


def admission_list(chunks: list[dict]) -> list[str]:
    # TODO: 缺失或非法 access_level 默认拒绝，不得改写为 public。
    raise NotImplementedError


def build_report() -> dict:
    # TODO: 让 JSON 报告中的每个数字都能从 chunks 复算。
    raise NotImplementedError
