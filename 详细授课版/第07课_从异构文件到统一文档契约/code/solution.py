"""第07课：registry loader、Markdown front matter 与统一文档契约。"""

from __future__ import annotations

import hashlib
import json
from pathlib import PurePosixPath


ALLOWED_METADATA = {"title", "tags", "updated_at"}


def parse_front_matter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        return {}, text
    lines = text.splitlines()
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("unclosed front matter") from exc
    metadata: dict[str, object] = {}
    for line in lines[1:end]:
        if ":" not in line:
            raise ValueError("invalid front matter line")
        key, raw_value = (part.strip() for part in line.split(":", 1))
        if key not in ALLOWED_METADATA:
            raise ValueError(f"unsupported metadata field: {key}")
        if key == "tags":
            metadata[key] = [tag.strip() for tag in raw_value.split(",") if tag.strip()]
        else:
            metadata[key] = raw_value
    body = "\n".join(lines[end + 1 :]).strip()
    return metadata, body


def parse_bytes(source_uri: str, raw: bytes) -> dict:
    suffix = PurePosixPath(source_uri).suffix.lower()
    if suffix not in {".txt", ".md"}:
        raise ValueError(f"unsupported format: {suffix}")
    try:
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("source is not valid UTF-8") from exc
    metadata, text = parse_front_matter(decoded) if suffix == ".md" else ({}, decoded)
    if not text.strip():
        raise ValueError("document body is empty")
    return {
        "content_hash": hashlib.sha256(raw).hexdigest(),
        "doc_id": hashlib.sha256(source_uri.encode("utf-8")).hexdigest()[:16],
        "metadata": metadata,
        "parse_status": "parsed",
        "source_uri": source_uri,
        "text": text.strip(),
    }


def parse_many(items: list[tuple[str, bytes]]) -> dict:
    parsed = []
    rejected = []
    for source_uri, raw in items:
        try:
            parsed.append(parse_bytes(source_uri, raw))
        except ValueError as exc:
            rejected.append({"error": str(exc), "source_uri": source_uri})
    return {"parsed": parsed, "rejected": rejected}


def main() -> None:
    markdown = (
        "---\n"
        "title: 退款指引\n"
        "tags: 退款, 客服\n"
        "updated_at: 2026-08-08\n"
        "---\n"
        "请先核对订单号。"
    ).encode("utf-8")
    output = parse_many(
        [
            ("knowledge/refund.md", markdown),
            ("knowledge/broken.md", b"---\ntitle: broken\nmissing delimiter"),
        ]
    )
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
