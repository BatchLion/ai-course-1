"""第07课练习起点：补齐 loader registry 与 front matter。"""


ALLOWED_METADATA = {"title", "tags", "updated_at"}


def parse_front_matter(text: str) -> tuple[dict, str]:
    # TODO: 只接受允许字段，移除正文中的 front matter。
    raise NotImplementedError


def parse_bytes(source_uri: str, raw: bytes) -> dict:
    # TODO: 按后缀调度、严格解码，并生成稳定 doc_id/content_hash。
    raise NotImplementedError


def parse_many(items: list[tuple[str, bytes]]) -> dict:
    # TODO: 正常项进入 parsed，失败项以 source_uri/error 进入 rejected。
    raise NotImplementedError
