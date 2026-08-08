"""第08课练习起点：保留源证据并建立默认拒绝的质量门。"""


def clean_text(text: str) -> str:
    # TODO: BOM、NFKC、控制字符、行尾空白与多余空行；保证幂等。
    raise NotImplementedError


def content_hash(text: str) -> str:
    # TODO: 使用UTF-8字节的SHA-256。
    raise NotImplementedError


def clean_record(record: dict) -> dict:
    # TODO: 同时保留original_text、source_content_hash与clean_content_hash。
    # TODO: 缩减超过60%或清洗为空时admitted=false，并记录命中规则。
    raise NotImplementedError


def analyze_documents(records: list[dict]) -> list[dict]:
    # TODO: 只让通过质量门的首个文档成为重复项canonical。
    raise NotImplementedError
