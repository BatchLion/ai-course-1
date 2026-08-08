"""第08课练习起点：补齐幂等清洗、质量标记和去重追踪。"""


def clean_text(text: str) -> str:
    # TODO: BOM、NFKC、控制字符、行尾空白与多余空行；保留中文标点。
    raise NotImplementedError


def clean_record(record: dict) -> dict:
    # TODO: 同时保留 doc_id/source_uri、缩减率、质量标记和内容哈希。
    raise NotImplementedError


def analyze_documents(records: list[dict]) -> list[dict]:
    # TODO: 按清洗后哈希去重，duplicate_of 指向首个原始来源。
    raise NotImplementedError
