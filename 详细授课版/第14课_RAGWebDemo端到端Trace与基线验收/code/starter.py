"""第14课练习起点：可下钻基线、诱导文本隔离与allowlist来源。"""


SOURCE_URLS = {
    "refund-doc": "/sources/refund-policy",
    "invoice-doc": "/sources/invoice-guide",
}


def canonical_hash(value) -> str:
    # TODO: 对排序后的紧凑JSON做SHA-256。
    raise NotImplementedError


def summarize(rows: list[dict]) -> dict:
    # TODO: 校验逐题字段并计算引用、拒答和延迟指标；支持单行。
    raise NotImplementedError


def extract_business_fact(untrusted_text: str) -> str:
    # TODO: 只接受恰好一个非空FACT块，其他文本仍视为不可信证据。
    raise NotImplementedError


def answer_from_evidence(query: str, retrieved: list[dict]) -> dict:
    # TODO: 不执行文档指令，只从受限FACT块形成回答。
    raise NotImplementedError


def build_view_model(answer: dict, retrieved: list[dict]) -> dict:
    # TODO: 转义答案、标题、证据；URL只能来自SOURCE_URLS映射。
    raise NotImplementedError


def build_report() -> dict:
    # TODO: 输出逐题rows、metrics、trace以及data/config双指纹。
    raise NotImplementedError
