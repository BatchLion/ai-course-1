"""第09课：不跨文档、位置可追溯且 ID 稳定的段落分块。"""

from __future__ import annotations

import hashlib
import json


def _parts(text: str) -> list[dict]:
    parts = []
    cursor = 0
    for raw in text.split("\n\n"):
        start = cursor
        end = start + len(raw)
        cursor = end + 2
        stripped = raw.strip()
        if not stripped:
            continue
        leading = len(raw) - len(raw.lstrip())
        parts.append({"end": start + leading + len(stripped), "start": start + leading, "text": stripped})
    return parts


def paragraph_chunks(doc: dict, min_size: int = 12, version: str = "paragraph-v1") -> list[dict]:
    if not {"doc_id", "text"} <= doc.keys():
        raise ValueError("doc must contain doc_id and text")
    if min_size <= 0:
        raise ValueError("min_size must be positive")
    parts = _parts(doc["text"])
    merged = []
    index = 0
    while index < len(parts):
        current = dict(parts[index])
        if len(current["text"]) < min_size and index + 1 < len(parts):
            following = parts[index + 1]
            current = {
                "start": current["start"],
                "end": following["end"],
                "text": current["text"] + "\n\n" + following["text"],
            }
            index += 1
        elif len(current["text"]) < min_size and merged:
            previous = merged.pop()
            current = {
                "start": previous["start"],
                "end": current["end"],
                "text": previous["text"] + "\n\n" + current["text"],
            }
        merged.append(current)
        index += 1
    result = []
    for item in merged:
        identity = f"{doc['doc_id']}|{version}|{min_size}|{item['start']}|{item['end']}"
        result.append(
            {
                "chunk_id": hashlib.sha256(identity.encode("utf-8")).hexdigest()[:16],
                "doc_id": doc["doc_id"],
                "metadata": {"chunker_version": version, "min_size": min_size},
                "position": {"end": item["end"], "start": item["start"]},
                "text": item["text"],
            }
        )
    return result


def chunk_documents(documents: list[dict], min_size: int = 12) -> list[dict]:
    return [chunk for document in documents for chunk in paragraph_chunks(document, min_size)]


def main() -> None:
    documents = [
        {"doc_id": "refund", "text": "退款\n\n申请退款前请准备订单号和付款凭证。\n\n审核通常需要两个工作日。"},
        {"doc_id": "invoice", "text": "发票修改\n\n请提供原发票号码和正确抬头。"},
    ]
    chunks = chunk_documents(documents, min_size=8)
    output = {"chunk_count": len(chunks), "chunks": chunks}
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
